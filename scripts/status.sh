#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
compose_all --profile agent --profile staging --profile image-build ps
echo
if ! command -v curl >/dev/null 2>&1; then
    echo "curl is not installed, so the login page was not probed."
    exit 0
fi
if curl -fsS -o /dev/null --max-time 5 http://127.0.0.1:8080/login; then
    echo "Login probe: http://127.0.0.1:8080/login responded."
else
    echo "Login probe: http://127.0.0.1:8080/login did not respond."
    echo "The controller may be stopped or still starting. This is not a health success."
fi
