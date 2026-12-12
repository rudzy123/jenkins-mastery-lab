#!/usr/bin/env python3
"""Reject lab configuration that disables authentication or exposes the host Docker daemon."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def active(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def main() -> int:
    errors = []
    casc = read("infrastructure/jenkins/casc/jenkins.yaml")
    compose = read("infrastructure/docker-compose.yml")
    image_build = read("infrastructure/docker-compose.image-build.yml")
    controller = read("infrastructure/jenkins/Dockerfile")
    agent = read("infrastructure/agents/Dockerfile")
    guard = read("infrastructure/jenkins/init.groovy.d/01-require-security.groovy")
    gitignore = read(".gitignore")

    if "allowsSignup: false" not in casc:
        errors.append("jenkins.yaml must set allowsSignup: false")
    if "anonymous" in casc.lower():
        errors.append("jenkins.yaml must not mention anonymous")
    if "useSecurity: false" in casc:
        errors.append("jenkins.yaml must not disable security")
    if '${JENKINS_ADMIN_PASSWORD}' not in casc:
        errors.append("jenkins.yaml must inject JENKINS_ADMIN_PASSWORD")
    if "Overall/Administer" not in casc:
        errors.append("jenkins.yaml must grant Administer to admin")
    if "webSocket: true" not in casc:
        errors.append("linux-agent must use a WebSocket inbound launcher")

    compose_active = active(compose)
    image_build_active = active(image_build)
    if "127.0.0.1:8080:8080" not in compose_active:
        errors.append("controller HTTP must bind 127.0.0.1:8080")
    if "0.0.0.0" in compose_active or '"8080:8080"' in compose_active:
        errors.append("default compose publishes Jenkins too broadly")
    if "docker.sock" in compose_active or "docker.sock" in image_build_active:
        errors.append("compose files must not reference the host Docker socket")
    if "privileged:" in compose:
        errors.append("default compose must not set privileged")
    if image_build.count("privileged: true") != 1:
        errors.append("image-build compose must mark exactly the DinD service privileged")
    if "I_UNDERSTAND_LAB_DIND" not in read("scripts/up-image-build.sh"):
        errors.append("image-build startup must require an explicit acknowledgement")
    if "127.0.0.1:8000:8000" not in compose:
        errors.append("staging must bind 127.0.0.1:8000")
    if "profiles: [\"agent\"]" not in compose and "profiles: ['agent']" not in compose:
        errors.append("the inbound agent must be behind the agent profile")

    for name, text in ("controller", controller), ("agent", agent):
        if "docker.sock" in text or "privileged" in text:
            errors.append(
                f"{name} Dockerfile must not use the host socket or privileged mode"
            )

    if "Refusing to finish startup" not in guard or "ConfigurationAsCode" not in guard:
        errors.append("startup security check is incomplete")
    if "runSetupWizard=false" not in controller:
        errors.append("controller image must disable the setup wizard only together with CasC")

    ignored = (
        ".env",
        "infrastructure/secrets/jenkins-agent-secret",
        "infrastructure/secrets/image-build-agent-secret",
    )
    for needle in ignored:
        if needle not in gitignore:
            errors.append(f".gitignore must ignore {needle}")

    down = read("scripts/down.sh")
    reset = read("scripts/reset-lab.sh")
    if "-v" in down or "volume rm" in down or "volume prune" in down:
        errors.append("down.sh must not delete volumes")
    if "delete-jenkins-home" not in reset:
        errors.append("reset-lab.sh must require an explicit confirmation")
    if "volume prune" in reset or "system prune" in reset:
        errors.append("reset-lab.sh must not prune unrelated Docker data")

    if errors:
        print("Security configuration check failed:")
        for error in errors:
            print(f"  {error}")
        return 1
    print("Security configuration check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
