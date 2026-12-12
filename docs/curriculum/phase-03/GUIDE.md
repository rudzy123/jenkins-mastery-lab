# Phase 03: First declarative pipeline

You read the root `Jenkinsfile` as a declarative model and add one stage yourself.

## Learning objectives

- Name `pipeline`, `agent`, `options`, `stages`, `steps`, and `post`.
- Explain `skipDefaultCheckout` and why checkout is still a stage.
- Add the integration tests as a stage.
- Say when JUnit XML is written relative to a test failure.

## Prerequisites

Phase 02: builds run on `linux`, controller executors are 0, the agent is online.

## Concepts

Declarative Pipeline is a structure checked before the run. The words `pipeline`, `agent`, `stages`, `stage`, `steps`, and `post` are the model, not free Groovy. A **step** is one action inside `steps`, such as `sh` or `checkout`. A **stage** groups steps and gives them a name in the log and the stage view.

`options` apply to the whole pipeline here: timestamps, a 30-minute timeout, discarder settings, and no concurrent builds. `disableConcurrentBuilds` queues a second build behind the first. It does not cancel it.

`post { always { junit ... } }` runs after the stages, including when a stage fails. pytest writes `reports/unit.xml` even when an assertion fails, so the report still appears. If pytest never started, the file is missing and `allowEmptyResults: false` fails in `post`. `cleanup` then still runs `cleanWs`.

Syntax: [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/).

## Architecture context

The job's SCM supplies `checkout scm`. The Jenkinsfile does not contain `file:///lab`. You can move the remote to GitHub in Phase 06 without rewriting checkout. The agent workspace is under `/home/jenkins/agent` inside the agent container, not in your host clone, except for the read-only `/lab` mount used as the Git server.

## Practical exercises

1. Read the root `Jenkinsfile` and write a one-line description of each stage before you look at the stage view of the last build.
2. Compare with `pipelines/declarative/Jenkinsfile`. List three directives the example has that the root file does not (`parameters`, `environment`, `when`, `retry`, or the success `post`).
3. Predict: if `pytest` fails, does `archiveArtifacts` in `post` still run? Why might `cleanWs` run even if `junit` fails?
4. Add a stage after Unit test that runs `pytest tests/test_integration.py --junitxml=reports/integration.xml`. Keep Lint and the unit stage. Publish both XML files. A reference shape is in `pipelines/declarative/Jenkinsfile`. Copy the idea, not the parameters, unless you also want that exercise.
5. Push a temporary assertion failure in a branch, build, and confirm the build is red and the test result is still on the build page. Revert the assertion. Do not leave the suite red.

## Commands

From the agent workspace's point of view the commands are the `sh` steps already in the file. On the host, the same tests are:

```bash
make test
```

In Jenkins, Build Now on `taskflow` after you commit the Jenkinsfile change. Pipeline script from SCM uses the commit you point at. An uncommitted edit on the host is not what the job runs, because the job clones Git.

## Expected outputs

A successful build shows an Integration test stage, or whatever name you chose, and Test Results includes `tests/test_integration.py`.

A build with one broken assertion is `FAILURE`. The test report contains that test as failed. The log's first assertion is the application failure. A later line about `cleanWs` is cleanup.

`pipelines/declarative/Jenkinsfile` is not what the `taskflow` job runs unless you changed Script Path. If you did that as an experiment, set it back to `Jenkinsfile` before Phase 04.

## Troubleshooting

"No test report files were found" in `post`, and pytest never printed a test name: the failure is earlier. Read upward. Classify install or lint before you edit the test.

The integration stage cannot find `.venv`: it ran on a different agent or workspace than Install. On this Jenkinsfile the stages share one agent because `agent` is on the pipeline, not on each stage. If you copied the parallel example, each branch has its own workspace and needs its own install.

Declarative validation errors mention the directive. That is pipeline syntax. No container is broken.

## Common mistakes

- Adding `cd /lab` and editing the read-only mount.
- Forgetting `mkdir -p reports` so pytest cannot write the XML. That becomes a test-runner error, not an assertion failure.
- Setting `allowEmptyResults: true` so a missing report looks green. The root file is intentionally strict for the unit report.
- Editing the Jenkinsfile in the Jenkins UI replay and forgetting the change is not in Git.

## Security considerations

Replay and "Pipeline script" in the job can run code that is not in Git. As the only admin, that is your own footgun. Prefer commits. Do not grant Job/Configure to a future developer just to let them replay.

The integration stage does not deploy and does not call Docker.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md` has the answers.

1. What does `skipDefaultCheckout(true)` change if you also have a Checkout stage?
2. Why put `junit` in `post` instead of only after pytest inside the test stage?
3. What is the difference between a stage and a step?

## Hands-on challenge

Add a `booleanParam` named `RUN_INTEGRATION` without looking at the example file, then open `pipelines/declarative/Jenkinsfile` and compare. Write down the first-run gotcha: parameters are saved after the first build. If your first build skipped the stage unexpectedly, explain why. Keep the root pipeline running integration tests by default so a green build still means both files ran.

## Verification criteria

- You can point to each top-level directive in the root `Jenkinsfile`.
- A build on the `linux` agent runs unit and integration tests and archives or publishes both reports.
- A deliberate assertion failure is visible under Test Results, and the branch is green again afterwards.
- Script Path is `Jenkinsfile`.

## Completion checklist

- [ ] Stage list written in your own words
- [ ] Integration stage added and built
- [ ] Red build observed and reverted
- [ ] `when` or parameters experimented with, and the default build still tests both files
- [ ] `CURRENT_PHASE` set to `04`

## Suggested Git commit message

```text
Publish TaskFlow integration tests from the pipeline.

Run the integration suite as its own stage so a unit failure is not the only JUnit file.
```

## Next-phase prerequisites

The root pipeline is green on `linux`. You can open a console log and separate a syntax error from a test error. Phase 04 uses a scripted example and a throwaway job so the root file can stay declarative.
