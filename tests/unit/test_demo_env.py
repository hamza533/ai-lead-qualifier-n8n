"""scripts/demo_env.py: the demo VM's .env keeps secrets and switches only demo settings."""

from scripts.demo_env import demo_settings, render

LOCAL = """# comment stays
GEMINI_API_KEY=keep-me
N8N_WEBHOOK_URL=http://localhost:5680/
N8N_URL=http://localhost:5680
N8N_API_KEY=old-instance-key
DRY_RUN=true
"""


def test_existing_keys_are_switched_and_secrets_kept() -> None:
    out = render(LOCAL, demo_settings("demo.example.com", 5, 3))
    assert "# comment stays" in out
    assert "GEMINI_API_KEY=keep-me" in out
    assert "N8N_WEBHOOK_URL=https://demo.example.com/" in out
    assert "N8N_URL=http://localhost:5678" in out
    assert "N8N_API_KEY=\n" in out
    assert "DRY_RUN=false" in out
    assert "old-instance-key" not in out


def test_missing_demo_keys_are_appended_once() -> None:
    out = render(LOCAL, demo_settings("demo.example.com", 5, 3))
    assert out.count("DEMO_DOMAIN=demo.example.com") == 1
    assert "DEMO_DAILY_LEAD_CAP=5" in out
    assert "DEMO_SUBMISSIONS_PER_IP_HOUR=3" in out
    assert render(out, demo_settings("demo.example.com", 5, 3)) == out
