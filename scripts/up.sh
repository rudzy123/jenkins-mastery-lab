#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
load_env
require_password
require_casc_baseline

echo "Building and starting the Jenkins controller on 127.0.0.1:8080."
echo "The agent, staging, and image-build profiles stay stopped."
echo "Refreshing the SHA-1 Git mirror mounted over /lab/.git."
bash "${ROOT}/scripts/refresh-sha1-mirror.sh"
git -C "${ROOT}" config core.hooksPath scripts/githooks
compose up -d --build jenkins

echo "Waiting up to 240 seconds for the login page."
for _ in $(seq 1 24); do
    if curl -fsS -o /dev/null --max-time 5 http://127.0.0.1:8080/login; then
        echo "Jenkins login page responded at http://127.0.0.1:8080/login"
        echo "Sign in as admin with the password from .env."
        echo "Operator checkpoint: leave the inbound agent stopped until Phase 02."
        exit 0
    fi
    sleep 10
done

echo "The login page did not respond within 240 seconds."
echo "This is not a successful health check. Recent controller logs follow."
compose logs --tail 80 jenkins || true
exit 2
