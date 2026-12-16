# Phase 00: Environment preparation

You prepare the workstation and prove TaskFlow works before Jenkins exists. Do not start Jenkins in this phase.

## Learning objectives

- Install or confirm the host tools the later phases call.
- Run TaskFlow's tests and linter, and read a failure.
- Create a local `.env` that Git will not commit.
- Create the local Git repository without pushing it anywhere.

## Prerequisites

Ubuntu, 32 GB of RAM is enough, Docker Engine, the Compose v2 plugin, Git, Python 3.11 or newer, and GNU Make. You can use the editor you already use. Cursor rules for this repo are in `AGENTS.md`.

## Concepts

A virtualenv is a directory of Python packages for this project, so you do not install FastAPI into the system interpreter. `pytest` runs the tests. `ruff` reports style and correctness issues without running the app. Make targets in this repo are thin wrappers around `scripts/`.

`GET /health` returns JSON. `POST /tasks` creates a task and returns `201`. A blank title returns `422`, which is FastAPI rejecting the body. `GET /tasks/99` returns `404`, which means the route worked and the task is absent. Those are different failures.

The tests use FastAPI's `TestClient`. They do not open port 8000. That keeps them deterministic: no leftover server, no port conflict.

## Architecture context

Nothing in `infrastructure/` needs to be running. The files are there so you can read them. `make validate` checks them without starting containers. Phase 01 is the first start.

## Practical exercises

1. Read `README.md`, `GUIDE.md`, and `docs/architecture/overview.md`.
2. Confirm the tools in Commands.
3. Copy `.env.example` to `.env` and set a password that `scripts/up.sh` will accept. Do not start Jenkins yet. You are only proving the file is ignored.
4. Run `make test`, `make lint`, and `make validate`.
5. Do the deliberate failure in `docs/curriculum/phase-00/exercises/failing-assertion.md`. Write the prediction before you run pytest.
6. Initialize Git locally if this directory is not already a repository. Do not add a remote and do not push.

## Commands

```bash
docker --version
docker compose version
docker info
git --version
python3 --version
make --version
cp .env.example .env
make test
make lint
make validate
git init --object-format=sha1
git rev-parse --show-object-format
git status --short
```

Python must print `3.11` or newer. If it does not, install a newer interpreter and do not "fix" the dependency pins.

Edit `.env` so `JENKINS_ADMIN_PASSWORD` is at least 16 characters from letters, digits, `.`, `_`, and `-`. The placeholder contains `replace-with`, which `make up` rejects later.

## Expected outputs

`docker info` prints the server version. Permission denied is not a pass. See Troubleshooting.

`make test` ends with a pytest summary. On the scaffold, that run was `17 passed`. The count stays 17 until you add tests. A line that says `failed` means you still have `tests/test_scratch.py` or you edited the app. FastAPI 0.168's test client emits a Starlette deprecation warning about `httpx`; `pyproject.toml` filters that one warning. It is not a TaskFlow failure.

`make lint` prints `All checks passed!` when ruff is clean.

`make validate` prints `PASS` for structure, security, secrets, and documentation. If Docker is available it also prints `PASS docker compose config`. It always prints that Jenkinsfile Groovy execution was skipped. That skip is honest. Do not mark it passed.

`git status --short` does not list `.env`. It also does not list `.venv/`.

## Troubleshooting

`python3 -m venv .venv` fails on Debian or Ubuntu when the `python3-venv` package is missing. Install that distro package. Do not use `--break-system-packages` on the system interpreter.

`make validate` fails on `docker compose config` if the Compose plugin is missing. That check is then a real failure, not a skip. Install the plugin. If the command is absent, the script prints `SKIP` and does not count it as a pass.

`docker info` permission denied on `/var/run/docker.sock` means your user cannot talk to the engine. `docker compose version` can still succeed, and `make validate` can still parse the Compose files, because parsing does not open the socket. Add your user to the `docker` group, or use the access path you already trust, and open a new shell. Do not chmod the socket to world-accessible. This is an infrastructure failure. Phase 01 cannot start until `docker info` works.

`git rev-parse --show-object-format` must print `sha1` for a repository Jenkins will read directly. `sha256` is a configuration problem for Phase 01, not a test failure. `make up` builds a SHA-1 mirror for the controller and leaves the host history in place. See `docs/troubleshooting/common-symptoms.md`.

A `422` you did not expect while curling a hand-started server is validation. Read the `detail` array. It names the field.

## Common mistakes

- Committing `.env` because `git add .` was used before `.gitignore` existed. If `git status` shows `.env`, unstage it. If you already committed it, rotate the password even though it is local, and remove the file from the index.
- Treating `404` and `422` as the same "bad request".
- Starting `make up` in this phase and then debugging Jenkins instead of the application.
- Assuming `make validate` means Jenkins parsed the Jenkinsfile.

## Security considerations

The password in `.env` will become the Jenkins admin password. It is still a secret. `.gitignore` lists `.env`. The secret scan does not know your password, so "the scan passed" does not prove you avoided `git add .env`. `git status` does.

Do not invent a GitHub token in this phase.

## Knowledge-check questions

Write answers before you open `docs/curriculum/SOLUTIONS.md`.

1. Why is `.env` gitignored when the password only protects a localhost Jenkins?
2. What does `422` from `POST /tasks` mean, compared with `404` from `GET /tasks/99`?
3. Why does `make down` keep the Jenkins home volume?

## Hands-on challenge

Add a task field in your head only: a `notes` string of at most 40 characters. List the tests you would add, the status code for a note that is too long, and whether the root `Jenkinsfile` would need a change if you did not add a test. Do not implement it. Phase 11's capstone is where application changes belong.

## Verification criteria

- `make test` passes.
- `make lint` passes.
- `make validate` passes the checks it could run, and you can point at the line that says Jenkinsfile execution was skipped.
- `git status` does not show `.env`.
- You deleted `tests/test_scratch.py` if you created it.
- Your evidence note names the failure class of the scratch test.

## Completion checklist

- [ ] Tool versions recorded in your evidence note
- [ ] `.env` created and untracked
- [ ] Test, lint, and validate run
- [ ] Scratch test created, observed, and deleted
- [ ] Local Git repository initialized, with no remote push
- [ ] `docs/curriculum/CURRENT_PHASE` left at `00` until you start Phase 01, then set to `01`

## Suggested Git commit message

```text
Add the Jenkins mastery lab baseline.

Scaffold TaskFlow, a localhost-only Jenkins lab, and the phase 00-11 curriculum without enabling advanced delivery paths.
```

That message matches the initial scaffold. Later Phase 00 commits, if you only added notes, should say so instead of claiming the scaffold.

## Next-phase prerequisites

Phase 01 needs this phase's tests green, Docker Compose working, `.env` set, and a local Git commit so `file:///lab` has a branch. You will start Jenkins then. Read `docs/operations/startup.md` before `make up`.
