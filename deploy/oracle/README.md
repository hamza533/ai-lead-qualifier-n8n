# Public demo on Oracle Cloud (Always Free)

One small VM runs the same Docker stack as development, plus:

- **Caddy** for HTTPS (Let's Encrypt), with a per-IP limit on lead submissions (`DEMO_SUBMISSIONS_PER_IP_HOUR`, default 3 per hour).
- **A daily lead cap** in n8n itself (`DEMO_DAILY_LEAD_CAP`, default 5 per 24 h). It keeps the free Gemini tier from running out: on 2026-11-27 the free tier allowed about 20 requests per model a day, and a lead needs 3. Over the cap:
  - the hosted form shows a "today's demo limit is reached" page;
  - the webhook answers `429 {"status": "demo_limit_reached"}`;
  - nothing is stored.
- **Nightly backups** of both databases, kept for 7 days in the `backups` volume.

Emails still only reach `DEMO_EMAIL_ALLOWLIST` (`DEMO_MODE=true`), so visitors' leads are researched, scored and drafted, and the Slack approval and HubSpot record happen in your accounts, but no email goes to a stranger. Cost: $0 on Oracle's Always Free tier plus the free tiers of Gemini, Tavily, HubSpot and Slack.

Why not Render, Vercel or Neon free tiers: see DECISIONS 65 (sleeping instances break approvals and schedules; n8n's constant polling uses up Neon's free compute; Vercel can't run a long-lived n8n server).

## 1. You: create the VM (about 20 minutes)

1. Sign up at <https://signup.cloud.oracle.com> (choose your home region carefully: Always Free resources live there). A card is needed for identity checks; Always Free resources aren't charged.
2. **Compute → Instances → Create instance:**
   - Image: **Canonical Ubuntu 24.04**.
   - Shape: **Ampere → VM.Standard.A1.Flex**, 2 OCPU and 12 GB memory. The Always Free allowance is 4 OCPU / 24 GB in total.
   - Networking: keep the new VCN with a public subnet, and **assign a public IPv4 address**.
   - SSH keys: **upload your public key**. Create one with `ssh-keygen -t ed25519 -f ~/.ssh/leadpilot_oracle` if you don't have one.
   - If it says "Out of capacity", try another availability domain or try again later. A1 capacity comes and goes.
3. **Open ports 80 and 443:** go to Networking → Virtual cloud networks → your VCN → the public subnet's **Default Security List** → Add ingress rules: source `0.0.0.0/0`, TCP, destination port `80`; and the same for `443`.
4. **Domain:** at <https://www.duckdns.org>, sign in and create a subdomain (for example `leadpilot-demo`), and set its IP to the VM's public IP. Your own domain works too: add an A record.
5. Send me: the VM's public IP, the domain, and the path of the SSH private key on your PC.

## 2. Me (or you): install and start

From the repo on your PC:

```bash
# one-time VM setup: Docker, uv, firewall (Oracle's images only allow SSH), clone the repo
ssh -i ~/.ssh/leadpilot_oracle ubuntu@<vm-ip> 'bash -s' < deploy/oracle/bootstrap.sh

# the VM's .env from your local one (same keys; HTTPS URL, demo caps, live writes)
uv run python -m scripts.demo_env <domain>          # writes .tmp/demo.env, prints key names only
scp -i ~/.ssh/leadpilot_oracle .tmp/demo.env ubuntu@<vm-ip>:leadpilot/.env

# start: builds Caddy, gets the certificate, migrates, creates credentials, imports workflows
ssh -i ~/.ssh/leadpilot_oracle ubuntu@<vm-ip> 'cd leadpilot && make demo-up'
```

Then:
- Open `https://<domain>/form/lead-form` and submit one test lead.
- Check that the Slack approval button opens `https://<domain>/form-waiting/...`.
- Sign in to the n8n editor at `https://<domain>/` with the owner email and `N8N_OWNER_PASSWORD` from `.env`.

## Operating it

| Task | Command (on the VM, in `~/leadpilot`) |
|---|---|
| Logs | `make demo-logs` |
| Update to the latest `main` | `git pull && make demo-up` |
| Stop / start | `make demo-down` / `make demo-up` |
| List backups | `make demo-backup` |
| Restore a backup | `make demo-down`, then `docker compose -f docker-compose.yml -f deploy/oracle/docker-compose.demo.yml up -d postgres`, then `docker compose -f docker-compose.yml -f deploy/oracle/docker-compose.demo.yml run --rm --entrypoint sh backup -c 'gunzip -c /backups/<file> \| psql -d postgres'`, then `make demo-up` |
| Change the caps | edit `DEMO_DAILY_LEAD_CAP` / `DEMO_SUBMISSIONS_PER_IP_HOUR` in `.env`, then `make demo-up` |
| Replay a lead | `make ops ACTION=replay LEAD=ld_…` |

## Notes

- **The editor is public, behind n8n's login.** The owner password is the generated `N8N_OWNER_PASSWORD`; keep it out of chat and screenshots.
- **The daily cap counts form and webhook leads in any 24 h** (rolling, not by calendar day), excluding spam and duplicates. `make eval` leads (`source = 'eval'`) are never capped. Gemini's free quota resets at midnight Pacific time.
- **Oracle may reclaim idle Always Free instances** (CPU, network and memory all under 20% for 7 days). A demo that gets occasional traffic and runs the scheduled workflows normally stays above that; if it gets reclaimed, recreate the VM and restore from a backup. Copy a backup off the VM now and then: `scp ubuntu@<vm-ip>:...`. The backups live in a Docker volume; `docker volume inspect leadpilot_backups` shows the path.
- **Data:** visitors' leads are personal data. The demo keeps the 30-day retention purge (`LEAD_RETENTION_DAYS`), and the free Gemini tier may use inputs to improve Google's products. The hosted form says it's a demo; don't use the free tier for a client's real leads.
