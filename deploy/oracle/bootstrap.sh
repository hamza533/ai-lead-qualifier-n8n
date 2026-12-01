#!/usr/bin/env bash
# One-time setup of a fresh Oracle Cloud Ubuntu 24.04 VM (Ampere A1, arm64) for the
# public LeadPilot demo. Run as the default `ubuntu` user:
#   ssh ubuntu@<vm-ip> 'bash -s' < deploy/oracle/bootstrap.sh
# Idempotent: safe to run again.
set -euo pipefail

REPO_URL=${REPO_URL:-https://github.com/hamza533/ai-lead-qualifier-n8n.git}
APP_DIR=${APP_DIR:-$HOME/leadpilot}

echo "== packages (Docker from Ubuntu's archive, git, make)"
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  docker.io docker-compose-v2 git make netfilter-persistent iptables-persistent
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"

echo "== uv (runs the Python admin scripts: migrate, credentials, import)"
if ! command -v uv >/dev/null 2>&1; then
  sudo snap install astral-uv --classic
fi

echo "== firewall: Oracle's Ubuntu images only allow SSH in iptables; open HTTP/HTTPS"
for rule in "-p tcp --dport 80" "-p tcp --dport 443" "-p udp --dport 443"; do
  # shellcheck disable=SC2086
  sudo iptables -C INPUT $rule -m state --state NEW -j ACCEPT 2>/dev/null \
    || sudo iptables -I INPUT 1 $rule -m state --state NEW -j ACCEPT
done
sudo netfilter-persistent save >/dev/null

echo "== code"
if [ ! -d "$APP_DIR/.git" ]; then
  git clone -q "$REPO_URL" "$APP_DIR"
else
  git -C "$APP_DIR" pull -q --ff-only
fi

echo "== done. Next (from your PC): copy .env to $APP_DIR/.env, then on the VM:"
echo "   cd $APP_DIR && make demo-up      (log out and back in first so 'docker' works without sudo)"
