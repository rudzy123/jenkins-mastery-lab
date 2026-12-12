# jenkins-mastery-lab

Hands-on Jenkins practice for someone who already builds software with an AI assistant and is new to Jenkins. The dummy application is **TaskFlow**, a small FastAPI service with an in-memory task list.

This repository is a local learning lab. It is not a production Jenkins platform.

Start with [GUIDE.md](GUIDE.md), then [Phase 00](docs/curriculum/phase-00/GUIDE.md). Cursor instructions for the lab are in [AGENTS.md](AGENTS.md).

## What you can run before Jenkins

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r app/requirements.txt -r requirements-dev.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another shell:

```bash
curl -fsS http://127.0.0.1:8000/health
```

Stop uvicorn with Ctrl-C. Tests and lint do not need Jenkins:

```bash
make test
make lint
make validate
```

## What is already wired

- TaskFlow and its tests
- A localhost-only Jenkins controller definition, with authentication left on
- An inbound agent that stays stopped until you complete the Phase 02 checkpoint
- A root `Jenkinsfile` that checks out, installs, lints, tests, records JUnit, and cleans the workspace
- Pipeline examples, a shared-library layout, and phases 00 through 11

Image builds and staging are opt-in. They are documented in [the lab boundaries](docs/security/lab-boundaries.md).

## Version pins

Jenkins `2.580.3` LTS on JDK 21, inbound-agent `3398.v6017b_7079644-1-jdk21`, and the Python packages in `app/requirements.txt` and `requirements-dev.txt`. Why those were chosen, and what is deliberately not pinned yet, is in [version selection](docs/architecture/version-selection.md).
