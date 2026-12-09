"""Public demo: DEMO_DAILY_LEAD_CAP limits form/webhook leads per 24 h (free API tiers)."""

from __future__ import annotations

import uuid
from collections.abc import Iterator

import httpx
import pytest

from tests.e2e.conftest import BROWSER_UA, PostLead, await_approval, sql, unique_email, wait_for

pytestmark = pytest.mark.e2e

CAP = 500  # DEMO_DAILY_LEAD_CAP in docker-compose.test.yml
FILLER = "test_cap_filler"  # a status nothing else reads (digest, reminders, error handler)


def _counted() -> int:
    rows = sql(
        "SELECT count(*) FROM leads WHERE received_at > now() - interval '24 hours' "
        "AND source IN ('form', 'webhook') AND status <> 'rejected_spam'"
    )
    return int(rows[0][0])


@pytest.fixture()
def demo_cap_reached() -> Iterator[None]:
    """Fill the 24 h window up to the cap with inert rows, then remove them."""
    missing = max(0, CAP - _counted())
    sql(
        "INSERT INTO leads (lead_id, lead_hash, source, status, completed_at) "  # noqa: S608
        f"SELECT 'ld_capfill_' || g, md5('capfill' || g || '{uuid.uuid4()}'), 'webhook', "
        f"'{FILLER}', now() FROM generate_series(1, {missing}) g"
    )
    assert _counted() >= CAP
    try:
        yield
    finally:
        sql(f"DELETE FROM leads WHERE status = '{FILLER}'")  # noqa: S608


def test_webhook_lead_over_the_cap_gets_429_and_is_not_stored(
    demo_cap_reached: None, post_lead: PostLead, lead: dict[str, str]
) -> None:
    lead = {**lead, "email": unique_email(lead["email"])}
    res = post_lead(lead)
    assert res.status_code == 429
    body = res.json()
    assert body["status"] == "demo_limit_reached"
    assert f"{CAP} leads a day" in body["message"]
    assert sql(f"SELECT count(*) FROM leads WHERE email = '{lead['email']}'") == [["0"]]  # noqa: S608


def test_capped_lead_is_not_claimed_so_it_can_be_sent_again_later(
    post_lead: PostLead, lead: dict[str, str]
) -> None:
    lead = {**lead, "email": unique_email(lead["email"])}
    # Fill the window, get capped, empty it again: the same lead is then accepted, not a duplicate.
    missing = max(0, CAP - _counted())
    sql(
        "INSERT INTO leads (lead_id, lead_hash, source, status, completed_at) "  # noqa: S608
        f"SELECT 'ld_capfill_' || g, md5('capfill2' || g), 'webhook', '{FILLER}', now() "
        f"FROM generate_series(1, {missing}) g"
    )
    try:
        assert post_lead(lead).status_code == 429
    finally:
        sql(f"DELETE FROM leads WHERE status = '{FILLER}'")  # noqa: S608
    res = post_lead(lead)
    assert res.status_code == 202, res.text
    # Let its pipeline reach the approval step (no more model calls after that), so it
    # can't add Gemini calls to the next test's counts.
    await_approval(res.json()["lead_id"])


def test_form_over_the_cap_explains_the_limit(demo_cap_reached: None, n8n_url: str) -> None:
    marker = str(uuid.uuid4())
    fields = {
        "field-0": "Priya Natarajan",
        "field-1": f"priya.{marker[:8]}@coastlineclinics.example",
        "field-2": "Coastline Clinics",
        "field-3": "coastlineclinics.example",
        "field-4": "COO",
        "field-5": "$50k-$150k",
        "field-6": f"We want a patient booking portal by spring. {marker}",
        "field-7": "",
    }
    with httpx.Client(headers={"User-Agent": BROWSER_UA}, timeout=30) as c:
        res = c.post(f"{n8n_url}/form/lead-form", files={k: (None, v) for k, v in fields.items()})
        assert res.status_code == 200
        # With Form Ending nodes n8n answers with a waiting URL; like the browser, poll the
        # execution status until it has left "running", then load the ending page.
        waiting = res.json()["formWaitingUrl"]
        base, query = waiting.split("?", 1)
        wait_for(lambda: c.get(f"{base}/n8n-execution-status?{query}").text != "running")
        page = c.get(waiting).text
    assert "demo limit is reached" in page
    assert sql(f"SELECT count(*) FROM leads WHERE payload->>'message' LIKE '%{marker}'") == [["0"]]  # noqa: S608
