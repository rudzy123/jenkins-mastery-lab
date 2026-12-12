#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

require_docker
echo "Stopping lab containers. Docker volumes are kept."
compose_all --profile agent --profile staging --profile image-build down --remove-orphans
echo "Stopped. Jenkins home is still in volume jenkins-mastery-lab_jenkins_home."
