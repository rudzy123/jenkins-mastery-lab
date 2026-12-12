#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
echo "Starting TaskFlow staging on 127.0.0.1:8000."
compose --profile staging up -d --build taskflow-staging
echo "Probe: curl -fsS http://127.0.0.1:8000/health"
