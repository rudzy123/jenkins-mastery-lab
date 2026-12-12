#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
echo "Building the controller and linux agent images. Containers are not started."
compose --profile agent build jenkins jenkins-agent
