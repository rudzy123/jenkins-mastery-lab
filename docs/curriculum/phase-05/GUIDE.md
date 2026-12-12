# Phase 05: Advanced pipeline execution

You run work in parallel, bound it with timeouts, and read build metadata.

## Learning objectives

- Explain why parallel branches in this lab each have an `agent`.
- Use `timeout`, `retry`, and `catchError` without hiding a real failure.
- Set `currentBuild.description` and find it on the build page.
- Predict what `retry` does to a deterministic test failure.

## Prerequisites

Phase 04 complete. The `linux` agent is online. You know the difference between a syntax failure and a step failure.

## Concepts

`parallel` runs branches at the same time. `failFast true` asks Jenkins to abort the other branches when one fails. Branches that do not declare an agent share the parent's workspace and can corrupt `.venv` or a JUnit file. `pipelines/parallel/Jenkinsfile` gives each branch its own agent and its own `cleanWs`. The outer pipeline uses `agent none` because there is no shared workspace.

`timeout` fails the block if it runs too long. It does not retry. `retry(2)` runs the block once and, on failure, once more. A wrong assertion fails twice. Retry helps a flaky network call. It does not help a wrong `assert`.

`catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE')` records a failed stage and lets later stages run. Use it only when you mean that. The root pipeline does not. A lint failure should fail the build.

`currentBuild` is the running build. `description`, `displayName`, and `result` are the fields you will actually use. Build causes and the change set come from the SCM plugin and the job type. A single Pipeline job has a weaker change set than multibranch. Do not be surprised if "changes" is empty until Phase 06.

`cleanWs` deletes the workspace, including `.venv`. The next build installs again. That is slower and reproducible.

[Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) lists `options`, `post` conditions (`always`, `success`, `failure`, `cleanup`), and `parallel`.

## Architecture context

Two parallel branches with `agent any` both land on `linux-agent` if it has two executors. CasC sets `numExecutors: 2` on that node. A third branch waits. That wait is an agent capacity issue, not a stuck controller. If you set the agent to one executor, the parallel example queues one branch. Try to predict which.

## Practical exercises

1. Read `pipelines/parallel/Jenkinsfile`. Count executors required to run all three branches at once.
2. Point a throwaway job at that file and build it. Watch the stage view.
3. Set `failFast` to `false` in a copy, break only the lint `sh` with `exit 1`, and see whether unit tests still finish. Restore `failFast true` in the committed example if you edited it. Prefer a throwaway job.
4. In a throwaway job, wrap `sh 'sleep 30'` in `timeout(time: 5, unit: 'SECONDS')`. Predict the result. Confirm the message mentions the timeout. That is a pipeline control failure you caused on purpose, not an infrastructure outage.
5. In the declarative example, `retry(2)` wraps pytest. Write what a failing assertion will look like in the log (how many pytest runs). You do not have to leave a red test in Git. A throwaway job is enough.
6. After a successful build of the declarative example, find the build description. It includes `APP_ENV`.

## Commands

```bash
make test
```

Jenkins-side, Build Now on the throwaway jobs. No new host service is required.

The declarative example's parameter `RUN_INTEGRATION` is a checkbox on the job after the first build. First-build behavior is discussed in that file's header comment.

## Expected outputs

The parallel stage view shows Lint, Unit test, and Integration test side by side when two or more executors are free. With one executor, some branches wait. The log of each branch contains its own `checkout`.

The 5-second timeout around `sleep 30` fails in about five seconds, not thirty. The message is a timeout from the step, and the shell may be killed.

A retried failing test shows two pytest executions. The build is still a failure.

## Troubleshooting

`Cannot allocate an executor` or a long wait: count labels and executors. Phase 02 left the controller at zero. Only the agent counts.

`cleanWs` not found: the `ws-cleanup` plugin is missing from the running controller. Compare `plugins.txt` with the Installed plugins page. An old image built before that id was added needs a rebuild. That is configuration.

Parallel junit files overwriting each other: the branches shared a workspace. Look for a missing `agent` on the branch.

## Common mistakes

- Retrying an assertion failure and calling the test flaky.
- `failFast` aborted a branch and you read the abort as the root cause. The first failure is the cause. The abort is the consequence.
- Setting a timeout of 5 seconds around `pip install` and treating the kill as a broken agent.
- Editing `currentBuild.result` to `SUCCESS` in `catchError` to make the capstone easier. Do not.

## Security considerations

Parallel branches run the Jenkinsfile's shell on the agent. More branches means more concurrent shells, not a new privilege boundary. They still must not receive the host Docker socket.

`timeout` around `input` matters in Phase 10 so a deploy approval cannot wait forever. An unbounded `input` holds an executor only if it is inside `node` or `agent`. The deployment example puts `input` on a stage that uses the default agent allocation carefully. When you add `input`, check whether an executor is held. Holding an executor while a human is at lunch is an operational bug.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. Why does each parallel branch declare `agent any`?
2. What does `failFast true` do to the branches that did not fail first?
3. How are `timeout` and `retry` different?

## Hands-on challenge

Add `currentBuild.displayName` so a successful `taskflow` build shows `taskflow-<git short sha>` or, if `GIT_COMMIT` is null, `taskflow-build-<number>`. Explain in the evidence note where `GIT_COMMIT` comes from. Keep the change if the tests still decide the result. A prettier name must not turn a red test green.

## Verification criteria

- You observed parallel branches and can say how many executors they needed.
- You have a timeout log and a retry log, from throwaway jobs.
- You can find description or display name on a build page.
- The root pipeline still fails on test failures.

## Completion checklist

- [ ] Parallel job built and the executor count explained
- [ ] failFast behavior observed
- [ ] Timeout and retry each observed once
- [ ] Display name or description exercise done
- [ ] `CURRENT_PHASE` set to `06`

## Suggested Git commit message

```text
Show the Git commit on the TaskFlow build name.

Keep test failures red when the display name is set.
```

Use that only if you kept the display-name change. Otherwise skip the commit.

## Next-phase prerequisites

You can read a stage view. Phase 06 adds GitHub. The controller stays on `127.0.0.1`. Read `docs/operations/github-integration.md` before creating any token.
