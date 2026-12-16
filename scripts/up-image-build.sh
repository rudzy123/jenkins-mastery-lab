#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
if [[ "${I_UNDERSTAND_LAB_DIND:-}" != "yes" ]]; then
    echo "Refusing to start the lab Docker daemon."
    echo "It is privileged and is not part of the default lab."
    echo "Read infrastructure/docker-compose.image-build.yml and docs/security/lab-boundaries.md."
    echo "Then re-run with I_UNDERSTAND_LAB_DIND=yes make up-image-build"
    exit 1
fi

load_env
require_password
secret="${ROOT}/infrastructure/secrets/image-build-agent-secret"
require_secret_file "${secret}"

echo "Starting privileged lab DinD and the image-build agent."
echo "The controller is not attached to the DinD network."
echo "Do not run untrusted pull requests on the image-build label."
bash "${ROOT}/scripts/refresh-sha1-mirror.sh"
compose_all --profile image-build up -d --build dind image-build-agent
echo "Create the image-build-agent node in Jenkins before expecting this agent to connect."
echo "This script does not report the agent as online."
