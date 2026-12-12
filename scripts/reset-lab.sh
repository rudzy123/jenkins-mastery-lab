#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

if [[ "${CONFIRM_RESET_LAB:-}" != "delete-jenkins-home" ]]; then
    echo "Refusing to delete lab volumes."
    echo "Re-run only when you mean to wipe controller state and the lab DinD data:"
    echo "  CONFIRM_RESET_LAB=delete-jenkins-home make reset-lab"
    echo "This does not prune unrelated Docker volumes or containers."
    exit 1
fi

require_docker
echo "Stopping lab containers."
compose_all --profile agent --profile staging --profile image-build down --remove-orphans

remove_volume() {
    local name="$1"
    if docker volume inspect "${name}" >/dev/null 2>&1; then
        docker volume rm "${name}"
        echo "Removed volume ${name}."
    else
        echo "Volume ${name} is not present."
    fi
}

remove_volume jenkins-mastery-lab_jenkins_home
remove_volume jenkins-mastery-lab_dind_data
echo "Host secret files under infrastructure/secrets/ were not deleted."
echo "They are invalid after this reset. Replace them from the new controller before starting agents."
