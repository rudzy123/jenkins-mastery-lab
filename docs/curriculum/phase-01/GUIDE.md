# Phase 01: Jenkins fundamentals

You start the controller, sign in, and run the root `Jenkinsfile` once. The agent stays stopped.

## Learning objectives

- Define controller, agent, job, build, executor, workspace, and plugin in terms of what you clicked.
- Confirm the setup wizard did not replace CasC.
- Create a Pipeline job from `file:///lab`.
- Read a console log from the top and match it to stages.

## Prerequisites

Phase 00 complete. `make validate` has been run. `.env` contains a non-placeholder password. The directory is a Git repository with at least one commit on the branch you will configure (`main` or `master`). A SHA-256 checkout stays SHA-256 on the host. `make up` mirrors it to SHA-1 for the controller.

## Concepts

A **controller** is the Jenkins process. Yours is the `jenkins` container. A **job** is a named configuration, such as `taskflow`. A **build** is one run of that job, numbered from 1. An **executor** is a slot that runs a build. The built-in node has two, which is why this phase works with no agent. A **workspace** is the directory for that run. A **plugin** adds a step or a UI section. `junit` and `timestamper` are plugins. The stage list in the log is not a plugin by itself. It is the pipeline model.

The root `Jenkinsfile` uses `agent any`, `skipDefaultCheckout`, then an explicit `checkout scm`. Checkout is a stage you can see. The SCM URL is the job configuration, not a URL inside the Jenkinsfile.

## Architecture context

`make up` starts only the controller, published on `127.0.0.1:8080`. CasC from `infrastructure/jenkins/casc/jenkins.yaml` creates `admin` and the offline `linux-agent` record. Python on the controller image is what lets this first build create a virtualenv. That is temporary. Phase 02 moves the work.

Official background: [Installing Jenkins with Docker](https://www.jenkins.io/doc/book/installing/docker/) and [Pipeline](https://www.jenkins.io/doc/book/pipeline/).

## Practical exercises

1. Read `docs/operations/startup.md`.
2. Run `make up`. If it exits 2, stop and classify the log. Do not continue to the job.
3. Open `http://127.0.0.1:8080`. Sign in as `admin`. Confirm there is no setup wizard.
4. Log out. Confirm you are sent to the login page. Anonymous read is not enabled.
5. Create the Pipeline job described in Commands.
6. Build it. While it runs, predict which stage installs pip packages and which stage runs pytest.
7. Open the console log. Find `ruff` and `pytest`. Open the test result on the build page.
8. Create a second, throwaway job named `taskflow-failure` whose pipeline script is only:

```groovy
pipeline {
    agent any
    stages {
        stage('Controlled failure') {
            steps {
                sh 'echo configuration-ok && exit 2'
            }
        }
    }
}
```

Predict the result before you build. Then classify it. Delete the throwaway job when you can explain the log. Do not put `exit 2` into the root `Jenkinsfile`.

## Commands

```bash
make up
make status
make logs
```

Job settings:

- New Item, name `taskflow`, type Pipeline
- Definition: Pipeline script from SCM
- SCM: Git
- Repository URL: `file:///lab`
- Branch specifier: `*/main` or `*/master`, whichever `git branch` shows
- Script Path: `Jenkinsfile`
- Save, then Build Now

`file:///lab` works because Compose mounts the repo at `/lab`. Inside the controller, `/lab/.git` is a SHA-1 mirror of the local branches. The job clones that into the workspace. It does not build in `/lab`, and it cannot write there.

## Expected outputs

`make up` prints `Jenkins login page responded at http://127.0.0.1:8080/login` when the probe succeeds.

The `taskflow` build result is success if Phase 00's tests still pass. The log contains stage names `Checkout`, `Install dependencies`, `Lint`, `Unit test`, and `Build verification`. Test Results shows the tests in `tests/test_app.py`.

`linux-agent` on the node list is offline. That is expected.

The throwaway job is a failure. The log contains `configuration-ok` and a shell exit code 2. pytest does not appear. That is not an application test failure.

## Troubleshooting

Use `docs/troubleshooting/common-symptoms.md`.

If checkout says the path is not a Git repository, you skipped `git init` or the commit. That is configuration of the lab, not a Jenkins bug.

If checkout says `dubious ownership`, read the symptom page. Do not chmod the whole workstation.

If Jenkinsfile loading or checkout says `mismatched algorithms: client sha1; server sha256`, the host repository is SHA-256. `make up` publishes a SHA-1 mirror for `file:///lab`. Read the symptom page. Do not set the controller's default hash to SHA-256.

If the build waits forever, look at the queue reason. `agent any` should use the built-in node. A wait means the executors are busy or `numExecutors` was already set to 0. Do not start the agent to get past a misread queue unless the queue names the `linux` label.

## Common mistakes

- Pasting the Jenkinsfile into the job instead of using SCM, then wondering why Git edits do nothing.
- Using `http://127.0.0.1:8080` as the Git repository URL.
- Treating the offline agent as a broken Phase 01.
- Reading only the bottom of the log, where `cleanWs` runs, and missing the earlier error.

## Security considerations

You are logged in as a full administrator on a controller that still runs builds. Do not install extra plugins from the update center in this phase. Do not open the port to your LAN. The password stays in `.env`.

The throwaway `sh 'exit 2'` is a local job you delete. It is not one of the insecure credential examples.

## Knowledge-check questions

Answers are in `docs/curriculum/SOLUTIONS.md`. Write yours first.

1. What is an executor, and where are the two executors this phase uses?
2. Why is the setup wizard disabled without also disabling authentication?
3. The throwaway job exits 2 before pytest. Which failure class is it, and which class is it not?

## Hands-on challenge

Without changing files, draw the path of one build: browser, controller, `/lab`, workspace, `.venv`, `reports/unit.xml`, archived artifact, `cleanWs`. Mark which of those survive `make down`. Check your drawing against `docs/architecture/overview.md` after you try.

## Verification criteria

- Login page on `127.0.0.1:8080`, wizard absent, logout returns to login.
- Build `#1` (or your first build) of `taskflow` is success, with JUnit results visible.
- You can quote the queue or log line that shows the built-in node ran it.
- The throwaway job failed the way you predicted, and you deleted it.
- `linux-agent` is still offline and you did not commit a secret.

## Completion checklist

- [ ] `make up` result recorded, including whether the probe succeeded
- [ ] Anonymous access checked
- [ ] `taskflow` job built from `file:///lab`
- [ ] Console log stages matched to the Jenkinsfile
- [ ] Controlled `exit 2` classified and the job removed
- [ ] `CURRENT_PHASE` set to `02` only when the list above is done

## Suggested Git commit message

```text
Record Phase 01 notes for the first Jenkins job.

Keep the controller baseline and the root Jenkinsfile unchanged.
```

Only commit files you meant to add, such as a redacted evidence note if you chose a tracked path. Do not commit `.env`.

## Next-phase prerequisites

Phase 02 needs a successful `taskflow` build on the built-in node and a controller you can still log in to. Read `docs/operations/agent-checkpoint.md` before you copy a secret.
