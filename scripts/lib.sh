#!/usr/bin/env bash
# Helpers for the lab scripts. Source this file. Do not run it directly.

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    echo "Source scripts/lib.sh from another lab script."
    exit 1
fi

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

compose() {
    local args=(-f "${ROOT}/infrastructure/docker-compose.yml" --project-name jenkins-mastery-lab)
    if [[ -f "${ROOT}/.env" ]]; then
        args+=(--env-file "${ROOT}/.env")
    fi
    docker compose "${args[@]}" "$@"
}

compose_all() {
    local args=(
        -f "${ROOT}/infrastructure/docker-compose.yml"
        -f "${ROOT}/infrastructure/docker-compose.image-build.yml"
        --project-name jenkins-mastery-lab
    )
    if [[ -f "${ROOT}/.env" ]]; then
        args+=(--env-file "${ROOT}/.env")
    fi
    docker compose "${args[@]}" "$@"
}

require_docker() {
    if ! command -v docker >/dev/null 2>&1; then
        echo "docker is not on PATH."
        exit 1
    fi
    if ! docker compose version >/dev/null 2>&1; then
        echo "docker compose is not available. Install the Docker Compose v2 plugin."
        exit 1
    fi
}

load_env() {
    local env_file="${ROOT}/.env"
    local line key value
    if [[ ! -f "${env_file}" ]]; then
        echo "Missing ${env_file}."
        echo "Copy .env.example to .env and set JENKINS_ADMIN_PASSWORD."
        exit 1
    fi
    while IFS= read -r line || [[ -n "${line}" ]]; do
        [[ -z "${line}" || "${line}" =~ ^[[:space:]]*# ]] && continue
        if [[ ! "${line}" =~ ^[A-Za-z_][A-Za-z0-9_]*= ]]; then
            echo ".env contains a line that is not KEY=VALUE. Refusing to load it."
            exit 1
        fi
        key="${line%%=*}"
        value="${line#*=}"
        if [[ "${value}" == \"* || "${value}" == \'* ]]; then
            echo ".env values must not be quoted."
            exit 1
        fi
        case "${key}" in
            JENKINS_ADMIN_PASSWORD) ;;
            *)
                echo "Unexpected variable in .env: ${key}"
                echo "This lab only reads JENKINS_ADMIN_PASSWORD from .env."
                exit 1
                ;;
        esac
        printf -v "${key}" '%s' "${value}"
        export "${key}"
    done < "${env_file}"
}

require_password() {
    local pw="${JENKINS_ADMIN_PASSWORD:-}"
    if [[ "${#pw}" -lt 16 ]]; then
        echo "JENKINS_ADMIN_PASSWORD must be at least 16 characters."
        exit 1
    fi
    if [[ "${pw}" == *replace-with* || "${pw}" == *change-me* || "${pw}" == *changeme* ]]; then
        echo "JENKINS_ADMIN_PASSWORD is still a placeholder."
        exit 1
    fi
    if [[ ! "${pw}" =~ ^[A-Za-z0-9._-]+$ ]]; then
        echo "JENKINS_ADMIN_PASSWORD may contain only letters, digits, '.', '_', and '-'."
        echo "The value is inserted into Jenkins Configuration as Code."
        exit 1
    fi
}

require_casc_baseline() {
    local yaml="${ROOT}/infrastructure/jenkins/casc/jenkins.yaml"
    if [[ ! -f "${yaml}" ]]; then
        echo "Missing ${yaml}"
        exit 1
    fi
    if ! grep -q 'allowsSignup: false' "${yaml}"; then
        echo "jenkins.yaml must keep allowsSignup: false."
        exit 1
    fi
    if ! grep -q 'Overall/Administer' "${yaml}"; then
        echo "jenkins.yaml must keep an Administer grant for the admin user."
        exit 1
    fi
    if grep -q 'anonymous' "${yaml}"; then
        echo "jenkins.yaml mentions anonymous. Refusing to start."
        exit 1
    fi
    if grep -q 'useSecurity: false' "${yaml}"; then
        echo "jenkins.yaml disables security. Refusing to start."
        exit 1
    fi
}

require_secret_file() {
    local path="$1"
    if [[ -d "${path}" ]]; then
        echo "Expected a file at ${path} but found a directory."
        echo "Docker creates a directory when a bind-mount source is missing."
        echo "Remove that accidental directory, then create the secret file as described in infrastructure/secrets/README.md."
        exit 1
    fi
    if [[ ! -f "${path}" ]]; then
        echo "Missing secret file: ${path}"
        echo "Create it at the operator checkpoint. Do not commit it."
        exit 1
    fi
    if [[ ! -s "${path}" ]]; then
        echo "Secret file is empty: ${path}"
        exit 1
    fi
    if grep -q -E 'PASTE|replace-me|replace-with|CHANGE_ME' "${path}"; then
        echo "Secret file still contains a placeholder: ${path}"
        exit 1
    fi
}
