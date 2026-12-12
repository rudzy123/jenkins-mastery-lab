#!/usr/bin/env python3
"""Check that the lab repository contains its expected files and balanced Jenkinsfile braces."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REQUIRED = [
    "README.md",
    "GUIDE.md",
    "AGENTS.md",
    "LICENSE",
    "Jenkinsfile",
    ".gitignore",
    ".env.example",
    ".dockerignore",
    "Makefile",
    "pyproject.toml",
    "requirements-dev.txt",
    "app/__init__.py",
    "app/main.py",
    "app/requirements.txt",
    "app/Dockerfile",
    "app/.dockerignore",
    "tests/conftest.py",
    "tests/test_app.py",
    "tests/test_integration.py",
    "infrastructure/docker-compose.yml",
    "infrastructure/docker-compose.image-build.yml",
    "infrastructure/jenkins/Dockerfile",
    "infrastructure/jenkins/plugins.txt",
    "infrastructure/jenkins/casc/jenkins.yaml",
    "infrastructure/jenkins/casc/README.md",
    "infrastructure/jenkins/init.groovy.d/01-require-security.groovy",
    "infrastructure/agents/Dockerfile",
    "infrastructure/agents/Dockerfile.image-build",
    "infrastructure/secrets/README.md",
    "infrastructure/staging/README.md",
    "pipelines/README.md",
    "pipelines/declarative/Jenkinsfile",
    "pipelines/scripted/Jenkinsfile",
    "pipelines/parallel/Jenkinsfile",
    "pipelines/multibranch/Jenkinsfile",
    "pipelines/security/Jenkinsfile",
    "pipelines/deployment/Jenkinsfile",
    "vars/notify.groovy",
    "vars/runTests.groovy",
    "vars/qualityCheck.groovy",
    "vars/archiveBuild.groovy",
    "vars/buildMetadata.groovy",
    "vars/buildInfoFromClass.groovy",
    "src/org/taskflow/jenkins/BuildInfo.groovy",
    "resources/org/taskflow/jenkins/metadata.template.txt",
    "scripts/lib.sh",
    "scripts/up.sh",
    "scripts/down.sh",
    "scripts/status.sh",
    "scripts/logs.sh",
    "scripts/up-agent.sh",
    "scripts/up-staging.sh",
    "scripts/up-image-build.sh",
    "scripts/reset-lab.sh",
    "scripts/test.sh",
    "scripts/lint.sh",
    "scripts/validate.sh",
    "scripts/build-images.sh",
    "docs/architecture/overview.md",
    "docs/architecture/version-selection.md",
    "docs/architecture/shared-library.md",
    "docs/troubleshooting/failure-classes.md",
    "docs/troubleshooting/common-symptoms.md",
    "docs/security/lab-boundaries.md",
    "docs/security/credentials.md",
    "docs/security/rbac-recovery.md",
    "docs/security/untrusted-pull-requests.md",
    "docs/security/insecure-examples.md",
    "docs/operations/startup.md",
    "docs/operations/agent-checkpoint.md",
    "docs/operations/github-integration.md",
    "docs/operations/reset-lab.md",
    "docs/operations/plugin-versions.md",
    "docs/operations/artifacts-and-containers.md",
    "docs/curriculum/README.md",
    "docs/curriculum/CURRENT_PHASE",
    "docs/curriculum/SOLUTIONS.md",
    "docs/curriculum/phase-11/RUBRIC.md",
    "docs/curriculum/phase-11/broken/README.md",
    "docs/curriculum/phase-11/broken/pipeline-syntax.groovy",
    "docs/curriculum/phase-11/broken/agent-label.groovy",
    "docs/curriculum/phase-11/broken/credential-failure.groovy",
    "docs/curriculum/phase-11/broken/casc-snippet.yaml",
    "docs/curriculum/phase-00/exercises/failing-assertion.md",
    ".github/pull_request_template.md",
    ".github/ISSUE_TEMPLATE/bug_report.md",
    ".github/ISSUE_TEMPLATE/learning_question.md",
    ".github/ISSUE_TEMPLATE/config.yml",
    "verification/README.md",
    "verification/checks/check_structure.py",
    "verification/checks/check_security.py",
    "verification/checks/check_secrets.py",
    "verification/checks/check_docs.py",
    "verification/evidence/README.md",
    "verification/evidence/TEMPLATE.md",
    "verification/evidence/.gitkeep",
]

GROOVY = [
    "Jenkinsfile",
    "pipelines/declarative/Jenkinsfile",
    "pipelines/scripted/Jenkinsfile",
    "pipelines/parallel/Jenkinsfile",
    "pipelines/multibranch/Jenkinsfile",
    "pipelines/security/Jenkinsfile",
    "pipelines/deployment/Jenkinsfile",
    "vars/notify.groovy",
    "vars/runTests.groovy",
    "vars/qualityCheck.groovy",
    "vars/archiveBuild.groovy",
    "vars/buildMetadata.groovy",
    "vars/buildInfoFromClass.groovy",
    "src/org/taskflow/jenkins/BuildInfo.groovy",
    "infrastructure/jenkins/init.groovy.d/01-require-security.groovy",
]


def strip_line_comments(text: str) -> str:
    kept = []
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("//") or stripped.startswith("#"):
            continue
        if "//" in line:
            line = line.split("//", 1)[0]
        kept.append(line)
    return "\n".join(kept)


def brace_delta(text: str) -> int:
    return strip_line_comments(text).count("{") - strip_line_comments(text).count("}")


def main() -> int:
    missing = [path for path in REQUIRED if not (ROOT / path).is_file()]
    for phase in range(12):
        guide = ROOT / f"docs/curriculum/phase-{phase:02d}/GUIDE.md"
        if not guide.is_file():
            missing.append(f"docs/curriculum/phase-{phase:02d}/GUIDE.md")
    if missing:
        print("Missing files:")
        for path in missing:
            print(f"  {path}")
        return 1

    unbalanced = []
    for path in GROOVY:
        delta = brace_delta((ROOT / path).read_text(encoding="utf-8"))
        if delta != 0:
            unbalanced.append(f"{path} ({delta:+d})")
    if unbalanced:
        print("Unbalanced braces (this is not a Jenkins parser):")
        for item in unbalanced:
            print(f"  {item}")
        return 1

    call_steps = (
        "vars/notify.groovy",
        "vars/runTests.groovy",
        "vars/qualityCheck.groovy",
        "vars/archiveBuild.groovy",
        "vars/buildMetadata.groovy",
    )
    for path in call_steps:
        if "def call" not in (ROOT / path).read_text(encoding="utf-8"):
            print(f"{path} does not define call")
            return 1
    library_path = ROOT / "src/org/taskflow/jenkins/BuildInfo.groovy"
    library_source = library_path.read_text(encoding="utf-8")
    if "package org.taskflow.jenkins" not in library_source:
        print("BuildInfo.groovy is missing its package")
        return 1
    if (ROOT / "resources/org/taskflow/jenkins/metadata.template.txt").stat().st_size == 0:
        print("metadata template is empty")
        return 1
    print(f"Structure check passed ({len(REQUIRED)} listed files plus 12 phase guides).")
    print("Jenkinsfile braces are balanced. Jenkins did not validate Pipeline syntax.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
