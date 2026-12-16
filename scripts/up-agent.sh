#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
load_env
require_password
secret="${ROOT}/infrastructure/secrets/jenkins-agent-secret"
require_secret_file "${secret}"

echo "Starting the linux-agent container. This does not by itself prove the node is online."
bash "${ROOT}/scripts/refresh-sha1-mirror.sh"
compose --profile agent up -d --build jenkins-agent
echo "In Jenkins, open the linux-agent node and confirm it is connected."
echo "If it stays offline, read the agent logs with: docker compose -f infrastructure/docker-compose.yml --project-name jenkins-mastery-lab --profile agent logs jenkins-agent"
echo "Do not paste the secret into the log or into Git."
