# Phase 08: Testing, linting, and quality gates

You make lint and tests fail the build on purpose, one at a time, and you read the log until the class is obvious.

## Learning objectives

- Separate a Ruff failure, a pytest failure, and a missing JUnit file.
- Keep `junit` in `post` so a failed test is still reported.
- Decide what a quality gate means when `allowEmptyResults` is true.
- Use the failure-class list without guessing.

## Prerequisites

Phase 07 left you able to log in as `admin`. The `taskflow` pipeline is green on `linux`. `make test` and `make lint` pass on the host.

## Concepts

A **quality gate** is a stage that fails the build when a signal is bad. In this lab the signals are Ruff and pytest. There is no coverage tool and no warnings plugin. Adding one is optional and not required to finish.

Ruff exits non-zero when a selected rule matches. The pipeline's `sh` step then fails. pytest exits non-zero when an assertion fails, and still writes JUnit XML.

`allowEmptyResults: true` lets a build pass the `junit` step when no XML exists. That hides a skipped test stage. The root pipeline uses `false` for `reports/unit.xml` so "we forgot pytest" is red. The declarative example uses `true` for a glob so a skipped integration file does not by itself fail `junit`. Know which file you are looking at.

## Architecture context

Tests run in the agent workspace virtualenv, created in Install dependencies. The host `.venv` is a different directory. A green `make test` and a red Jenkins build can both be true if the Jenkinsfile is not the commit you tested, or the agent is on an old checkout.

Reports are archived from the workspace and then `cleanWs` deletes the workspace. The copy that remains is the archived artifact on the build.

## Practical exercises

Do these on a branch you will revert or fix. Predict the first error line before each build.

1. **Lint.** Add an unused import in `app/main.py`. Run `make lint` and see Ruff's code. Commit, build Jenkins, and find the same code in the console. Revert the import.
2. **Test.** Break one assertion in `tests/test_app.py`. Build. Open Test Results and the console. Confirm the build is red and the test name is listed. Restore the assertion.
3. **Missing report.** In a throwaway job, delete the `pytest` line and keep `junit` with `allowEmptyResults: false`. Build. The `junit` message appears because pytest did not run. Classify it as a pipeline or configuration mistake, not an application test failure.
4. Compare the three logs side by side in your evidence note. Three headings, three classes.

Host commands for the first two, before you spend a Jenkins executor:

```bash
make lint
make test
```

## Commands

```bash
make lint
make test
```

Jenkins: Build Now on `taskflow` after each commit. Revert with `git checkout -- app/main.py tests/test_app.py` or `git revert`, then build again so the branch you merge later is green.

## Expected outputs

Ruff prints a rule id such as `F401` for an unused import, and a file path. Jenkins fails in the Lint stage. Test Results may be missing or may contain the previous pattern depending on whether pytest ran. In the root file, Lint is before Unit test, so a lint failure means pytest did not run and `junit` in `post` also complains that `reports/unit.xml` is missing. **The first error is the lint error.** The JUnit message is a consequence. Write that down. It is the most common misread in this phase.

A broken assertion prints `FAILED tests/test_app.py::...` and the build's test report shows a failure. Lint already passed.

A missing XML file prints that no test report files were found, and there is no `FAILED` line from pytest.

## Troubleshooting

You "fixed" the lint by deleting the Lint stage. The phase is not complete. Put the stage back.

The agent used a stale virtualenv and did not see your new Ruff: `cleanWs` should have removed it. If not, wipe the workspace for the job and rebuild.

`make lint` passes and Jenkins fails on an older commit: the job did not check out your branch. Look at the commit hash in the build.

## Common mistakes

- Classifying the follow-on JUnit error as the cause of a lint failure.
- Setting `allowEmptyResults: true` on the root pipeline to silence that follow-on error, which also silences a skipped test stage.
- Updating the assertion to match a bug so the build goes green.
- Running only `make test` and never looking at a Jenkins log. The point is the log.

## Security considerations

Failing a build is a control. A developer who can edit the Jenkinsfile can delete the gate. Review pipeline changes the way you review application changes. The `developer` user from Phase 07 should not have Job/Configure.

Do not put secrets in a test name or an assertion message. They show up in JUnit on the build page.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. How do you tell a lint failure from a test failure in the log?
2. Why can `allowEmptyResults: true` hide a skipped test stage?
3. How is a missing JUnit file different from a failed assertion?

## Hands-on challenge

Add a stage that runs `ruff check` and fails the build, if your root file somehow lost it, or add a second Ruff command that checks `verification` as well. Explain whether a failure in `verification/checks` is an application test failure or a lab-tooling failure. Keep `app` and `tests` in the gate either way.

## Verification criteria

- Three builds or local runs, one per failure mode, with the first error identified.
- The tree is green again: `make test`, `make lint`, and a Jenkins build.
- You can explain the extra JUnit error after a lint failure without calling it the root cause.

## Completion checklist

- [ ] Lint failure observed and reverted
- [ ] Test failure observed in JUnit and reverted
- [ ] Missing-report failure observed on a throwaway job
- [ ] Evidence note has three classes
- [ ] `CURRENT_PHASE` set to `09`

## Suggested Git commit message

```text
Keep lint and unit reports as TaskFlow quality gates.

Fail the pipeline on Ruff and pytest without treating a missing report as a passed suite.
```

Use this if you changed the Jenkinsfile. If you only experimented, do not commit the broken import.

## Next-phase prerequisites

The pipeline is green and you trust the log order. Phase 09 loads `vars/` as a folder library. Read `docs/architecture/shared-library.md`.
