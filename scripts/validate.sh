#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

cd "${ROOT}"
status=0

run_check() {
    local name="$1"
    shift
    echo "== ${name} =="
    if "$@"; then
        echo "PASS ${name}"
    else
        echo "FAIL ${name}"
        status=1
    fi
    echo
}

run_check "repository structure" python3 verification/checks/check_structure.py
run_check "security configuration" python3 verification/checks/check_security.py
run_check "committed secrets" python3 verification/checks/check_secrets.py
run_check "documentation navigation" python3 verification/checks/check_docs.py

echo "== Docker Compose configuration =="
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
    if compose config >/dev/null && compose_all --profile image-build config >/dev/null; then
        echo "PASS docker compose config"
    else
        echo "FAIL docker compose config"
        status=1
    fi
else
    echo "SKIP docker compose config: docker compose is not available."
    echo "This was not treated as a pass."
fi
echo

echo "== Jenkinsfile Groovy execution =="
echo "SKIP Jenkins did not parse the Jenkinsfiles."
echo "A brace balance check ran inside the structure check. That is not Pipeline validation."
echo "Use the Pipeline Syntax page or a replay on your controller when it is running."
echo

exit "${status}"
