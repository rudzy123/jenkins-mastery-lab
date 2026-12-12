# TaskFlow Jenkins mastery lab

This guide is the map. Each phase has its own instructions in `docs/curriculum/phase-XX/GUIDE.md`. Do the phases in order. The mastery checklist is at the end of this file.

## Project purpose

You will run a real Jenkins controller on your Ubuntu workstation and use it to build TaskFlow, a small FastAPI application. The application is intentionally boring. The subject of the lab is Jenkins: controllers, agents, Pipeline-as-code, GitHub, credentials, shared libraries, artifacts, and a careful deployment.

The lab is production-inspired and not production-ready. Authentication is on. The controller listens only on `127.0.0.1`. Several advanced paths are templates you turn on yourself.

## Learning philosophy

Predict, then run, then read the log. The phase guides separate instructions from [solutions](docs/curriculum/SOLUTIONS.md). Write your prediction before you open that file.

You are learning to name a failure before you change configuration. The classes are configuration, infrastructure, pipeline syntax, application test, credential, agent, and GitHub integration. They are defined in [failure classes](docs/troubleshooting/failure-classes.md).

Cursor may edit the repository with you. [AGENTS.md](AGENTS.md) tells it to stay on `docs/curriculum/CURRENT_PHASE`, to run the checks it can run, and to stop at operator checkpoints. You still have to understand the diff. An agent that claims a Jenkins build passed without a build number is wrong.

## Overall architecture

```text
your browser --127.0.0.1:8080--> Jenkins controller
                                      |
                                      | WebSocket on the lab network
                                      v
                                 linux-agent   (stopped until Phase 02)
                                      |
                                      | HTTP on the lab network, Phase 10
                                      v
                              taskflow-staging  (stopped until you start it)

image-build agent ----tcp:2375---- privileged DinD
(opt-in, separate network; the controller is not on that network)
```

| Piece | Role |
| --- | --- |
| `app/` | TaskFlow. In-memory tasks. No database. |
| `tests/` | Unit and integration tests through the ASGI stack. |
| `infrastructure/docker-compose.yml` | Controller, optional agent, optional staging. |
| `infrastructure/jenkins/casc/jenkins.yaml` | Security and the `linux-agent` record. |
| `Jenkinsfile` | The pipeline a job should run. |
| `pipelines/` | Examples that are not selected automatically. |
| `vars/`, `src/`, `resources/` | Shared library sources. Not loaded until Phase 09. |
| `docs/curriculum/` | Phases 00 through 11. |

A controller is the Jenkins process that stores configuration, schedules builds, and serves the UI. An agent is a separate process that checks out code and runs steps. An executor is one slot on a controller or agent. A workspace is the directory where that build's files live.

Details and version pins: [architecture overview](docs/architecture/overview.md), [version selection](docs/architecture/version-selection.md).

## Curriculum navigation

Update `docs/curriculum/CURRENT_PHASE` only after that phase's checklist is done. Estimated time assumes you already use Git, Python, and Docker, and that Jenkins is new.

| Phase | Focus | Estimate |
| --- | --- | --- |
| [00](docs/curriculum/phase-00/GUIDE.md) | Environment preparation | 2–3 hours |
| [01](docs/curriculum/phase-01/GUIDE.md) | Jenkins fundamentals | 3–4 hours |
| [02](docs/curriculum/phase-02/GUIDE.md) | Controllers and agents | 3–4 hours |
| [03](docs/curriculum/phase-03/GUIDE.md) | First declarative pipeline | 4 hours |
| [04](docs/curriculum/phase-04/GUIDE.md) | Declarative versus scripted | 4 hours |
| [05](docs/curriculum/phase-05/GUIDE.md) | Advanced pipeline execution | 4–5 hours |
| [06](docs/curriculum/phase-06/GUIDE.md) | GitHub and multibranch | 5 hours |
| [07](docs/curriculum/phase-07/GUIDE.md) | Security, credentials, and RBAC | 5–6 hours |
| [08](docs/curriculum/phase-08/GUIDE.md) | Testing, linting, and quality gates | 3–4 hours |
| [09](docs/curriculum/phase-09/GUIDE.md) | Groovy shared libraries | 4–5 hours |
| [10](docs/curriculum/phase-10/GUIDE.md) | Containers, artifacts, and deployment | 5–6 hours |
| [11](docs/curriculum/phase-11/GUIDE.md) | Operations and capstone | 8–12 hours |

The index is [docs/curriculum/README.md](docs/curriculum/README.md).

## How to start Jenkins

Do this in Phase 01, after Phase 00's checks pass.

```bash
cp .env.example .env
# Edit .env. Set a local password of at least 16 letters, digits, '.', '_', or '-'.
make up
```

`make up` builds the controller image and starts only that service. The first build downloads Jenkins and plugins and can take several minutes. When the login page responds, the script says so. If it exits 2, the page did not respond in time. That is not a healthy controller. Read `make logs`.

`make up` does not start the agent.

## How to access Jenkins

Open [http://127.0.0.1:8080](http://127.0.0.1:8080). Sign in as `admin`. The password is the value in `.env`, not a password stored in Git.

The setup wizard should not appear. Configuration as Code already created the admin user and a matrix rule that grants only that user Administer. Log out and confirm the UI asks you to sign in again. Anonymous users have no access.

If port 8080 is already used by something else, stop that other program or change the host port in `infrastructure/docker-compose.yml` and the CasC URL together. Do not bind `0.0.0.0`.

## How to initialize the first pipeline

Phase 01 has the click-by-click version. The short form:

1. Create a local Git commit so `file:///lab` is a repository. The controller sees this repo at `/lab` through a read-only mount.
2. In Jenkins, choose New Item, name it `taskflow`, and pick Pipeline.
3. Under Pipeline, choose "Pipeline script from SCM".
4. SCM: Git. Repository URL: `file:///lab`. Branch: `*/main` or `*/master`, matching your default branch.
5. Script Path: `Jenkinsfile`.
6. Save, then Build Now.

The job definition lives in Jenkins home, which is a Docker volume. The pipeline text lives in Git. That split is the point of Pipeline-as-code.

## How to use Cursor during exercises

Open the phase guide in the editor. Ask Cursor for the current exercise only. It should follow [AGENTS.md](AGENTS.md): read the guide, edit only what the exercise needs, run `make test` or `make lint` when code changed, and stop before the next phase.

Review the diff yourself. Reject changes that disable authentication, add a tunnel, mount the host Docker socket, or commit a secret.

## How to create GitHub branches

Phase 00 creates the local repository. Phase 06 creates the private GitHub repository. This scaffold does not create a remote and does not push.

```bash
git checkout -b phase-03-integration
# edit, then
git add Jenkinsfile
git commit -m "Add the integration stage to the TaskFlow pipeline"
git push -u origin HEAD
```

Use the commit message in the phase guide when it matches the change you made.

## How to open pull requests

On GitHub, open a pull request from your feature branch into the default branch of your private repository. The GitHub CLI form, when you want it, is:

```bash
gh pr create --title "Short title" --body "What changed and how you verified it."
```

Use the repository's pull request template. Paste the Jenkins build number and result. Do not paste credentials or agent secrets. Branch protection and required status checks are a Phase 06 exercise. This lab does not merge for you.

## How to verify Jenkins builds

A build is verified when you can point at evidence:

- Build number and result in the Jenkins UI
- The stage that failed, if any
- The first error in the console log, not the last cleanup message
- JUnit results when tests ran
- Archived files on the build page when the pipeline archives them

`make status` shows this Compose project and probes the login page. A response from the login page means the UI is up. It does not mean your pipeline passed.

`make validate` checks the repository. It does not start Jenkins and it does not parse Jenkinsfiles with the Pipeline compiler. The script says that explicitly.

## How to record evidence

Copy [verification/evidence/TEMPLATE.md](verification/evidence/TEMPLATE.md) to `verification/evidence/phase-01.local.md` and fill it in. Files matching `verification/evidence/*` are gitignored except the template, the README, and `.gitkeep`. That keeps a secret you accidentally paste out of Git. If you want to commit evidence, redact it and put it in a path you add on purpose.

Record the failure class, the first log line that explains it, and what you changed.

## How to recover from common failures

| What you see | Where to go |
| --- | --- |
| `make` or Docker says the daemon is down | [Common symptoms](docs/troubleshooting/common-symptoms.md) |
| Login page never returns | `make logs`, then startup in [operations](docs/operations/startup.md) |
| Build sits in the queue | [Agent checkpoint](docs/operations/agent-checkpoint.md) |
| You locked yourself out of the UI | [RBAC recovery](docs/security/rbac-recovery.md) |
| GitHub never calls Jenkins | [GitHub integration](docs/operations/github-integration.md) |
| You cannot tell what kind of failure it is | [Failure classes](docs/troubleshooting/failure-classes.md) |

Restore `infrastructure/jenkins/casc/jenkins.yaml` from Git if an authorization edit will not boot. Then `make up` again. Do not turn security off to recover.

## How to reset the lab safely

`make down` stops the lab containers and keeps volumes. Your jobs and the agent secret survive.

This deletes controller state and the lab DinD disk, and nothing else:

```bash
CONFIRM_RESET_LAB=delete-jenkins-home make reset-lab
```

It does not run `docker volume prune` or `docker system prune`. Secret files on the host are left in place and are no longer valid. Read new agent secrets from the UI. The procedure is [reset the lab](docs/operations/reset-lab.md).

## How to progress between phases

1. Finish the phase checklist.
2. Write the evidence note.
3. Commit, using the suggested message if it is accurate.
4. Change `docs/curriculum/CURRENT_PHASE` to the next number.
5. Read the next guide's prerequisites before editing.

Do not enable the image-build profile before Phase 10. Do not point multibranch at a public repository.

## Mastery checklist

Use the mastery checklist only after Phase 11. You can explain, and you have evidence for, each line:

- TaskFlow's routes, validation errors, and in-memory limit
- Why the controller binds to localhost and why anonymous has no permission
- Why builds move off the controller, and how the inbound secret is stored
- A declarative pipeline you can read stage by stage
- What the CPS runtime pauses on, and how that differs from declarative validation
- Parallel workspaces, timeouts, retries, and post conditions
- Why a webhook from GitHub cannot reach this controller, and what Scan Now does instead
- Credential binding, masking limits, and a non-admin role
- A lint failure and a test failure, distinguished from the log
- A folder-scoped shared library and why a global library would be trusted
- Archived artifacts versus an image tag versus a registry you did not deploy
- A staging smoke test and a rollback to the previous tag
- One deliberately broken pipeline, classified and fixed
- The privileged DinD tradeoff, including why untrusted pull requests must not use that agent

## Official references

- [Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/)
- [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Installing Jenkins with Docker](https://www.jenkins.io/doc/book/installing/docker/)
- [Securing Jenkins](https://www.jenkins.io/doc/book/security/)
- [Using credentials](https://www.jenkins.io/doc/book/using/using-credentials/)
- [Shared libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/)
- [Multibranch Pipeline](https://www.jenkins.io/doc/book/pipeline/multibranch/)
