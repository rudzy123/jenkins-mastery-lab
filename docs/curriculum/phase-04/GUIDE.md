# Phase 04: Declarative versus scripted pipelines

You compare two syntaxes that share one execution engine.

## Learning objectives

- Explain continuation-passing style in terms of a pause at each step.
- Say what declarative validation checks before any `sh` runs.
- Run the scripted example and read a thrown error.
- Recognize a serialization or CPS mismatch as a pipeline runtime failure.

## Prerequisites

Phase 03's declarative pipeline is green on the `linux` agent. Read `pipelines/README.md` once before the exercises.

## Concepts

The plugin `workflow-cps` runs the pipeline. It rewrites the program into continuation-passing style. At a step such as `sh` or `checkout`, Jenkins can save the program state and resume later. That is why a controller restart does not always kill a running pipeline, and why values that live across a step must be serializable.

**Scripted Pipeline** is Groovy in that runtime. `node('linux')` allocates an executor and a workspace until the block ends. `stage` names a section. `try` / `catch` / `finally` are Groovy. `finally` is where you publish reports if you want them on failure. Swallowing the exception marks the build successful unless you set the result and still fail the build. The example rethrows.

**Declarative Pipeline** (`pipeline-model-definition`) parses a model, rejects a misplaced directive, then runs the model on the same CPS runtime. `script { }` is a small scripted region. It is not a second engine.

A declarative syntax error fails in the validator. Stages before the bad directive do not run, because the run has not started. A scripted error at the last stage happens after earlier stages succeeded.

Further reading: [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/) and [CPS method mismatches](https://www.jenkins.io/doc/book/pipeline/cps-method-mismatches/).

## Architecture context

`pipelines/scripted/Jenkinsfile` is not the multibranch script path. You will point a throwaway job at it or paste it into a job you delete. The root `Jenkinsfile` stays declarative so Phase 05 and later have a stable job.

The scripted example uses `node { }` with no label so it can run on any executor. After Phase 02 the only executors are on `linux-agent`, so "any" and "linux" are the same machine until you add another node. Change the example to `node('linux')` if you want the label to be obvious in the log.

## Practical exercises

1. Read `pipelines/scripted/Jenkinsfile`. Mark `node`, `stage`, `try`, `catch`, `finally` in the margin.
2. Predict: if Unit test fails, does Build verification run? Does Report and clean run?
3. Create a job `taskflow-scripted` with Script Path `pipelines/scripted/Jenkinsfile`, SCM still `file:///lab`. Build it.
4. Introduce a syntax error only in a copy of the declarative pipeline inside another throwaway job: delete a closing brace in the pasted script. Build. Confirm the log fails before Checkout. Restore by deleting the job, not by editing the root file.
5. In the scripted job, put a nonsense method call after Checkout, such as `this.isNotAStep()`. Build. Confirm Checkout ran and the later stage did not. That timing difference is the lesson. Fix the job.
6. Read one CPS mismatch from the Jenkins documentation and write, in your evidence note, a single sentence on why holding a non-serializable object across `sh` fails.

## Commands

The scripted `sh` steps match the root pipeline's venv and pytest invocation. The job configuration is the same Git URL as Phase 01 with a different Script Path.

```bash
make test
```

Host tests do not prove the scripted Jenkinsfile is valid. Jenkins does, when you build the throwaway job.

## Expected outputs

The scripted build succeeds and the description on the build is `Scripted TaskFlow pipeline` when the `currentBuild.description` line runs.

A missing brace in declarative fails with a workflow or parser message and no `pytest` output.

`this.isNotAStep()` fails after Checkout. The log shows Checkout's steps, then an exception. That is a pipeline runtime or syntax failure, depending on the exact exception. It is not an application test failure. Write down which message you saw.

## Troubleshooting

`scripts not permitted` or a sandbox rejection means the job is sandboxed and the call is not approved. Do not approve it. The scripted example uses normal steps. A sandbox rejection on `node` or `sh` means the job is running as an untrusted user without those approvals, which is a configuration problem for a single-admin lab. Note it and keep the job owned by `admin` for this phase. Phase 07 is where restricted users belong.

`java.io.NotSerializableException` is the CPS issue from the concepts section. The class name in the exception is the object you must not keep across a step.

## Common mistakes

- Describing scripted pipeline as "the same thing with braces". The execution model is the content of this phase.
- Catching an error, printing it, and not rethrowing, so the build is green.
- Replacing the root `Jenkinsfile` with the scripted one and blocking later phases.
- Approving a script signature you do not understand because a dialog offered it.

## Security considerations

Script approval dialogs change what sandboxed pipelines can do for the whole controller. Dismiss approvals you did not intend. Do not approve signatures that read the filesystem or the Jenkins model.

A scripted `sh` with a double-quoted Groovy string interpolates before the shell runs. The example's pytest `report` path is a constant you defined. Do not extend that pattern to credentials. Phase 07 shows the safe form.

## Knowledge-check questions

Answer, then open `docs/curriculum/SOLUTIONS.md`.

1. What does the CPS runtime pause on?
2. Why can a declarative syntax error fail before Checkout?
3. Why does the scripted example rethrow `err` after setting `currentBuild.result`?

## Hands-on challenge

Rewrite only the Lint stage as a `script { }` block inside the declarative root pipeline, then put it back. In your evidence note, say what you could do inside `script` that you could not do as a pure `sh` step, and what you gave up in validation.

## Verification criteria

- `taskflow-scripted` has one successful build, or you can explain the failure class if it did not.
- You have a log excerpt of a declarative failure with no Checkout stage.
- You have a log excerpt of a mid-pipeline scripted failure after Checkout.
- The root `Jenkinsfile` is still the declarative pipeline the `taskflow` job runs.

## Completion checklist

- [ ] `pipelines/README.md` execution-model section read
- [ ] Scripted job built
- [ ] Early declarative failure captured
- [ ] Mid-pipeline scripted failure captured
- [ ] No unwanted script approvals saved
- [ ] `CURRENT_PHASE` set to `05`

## Suggested Git commit message

```text
Document the scripted pipeline exercise notes.

Leave the root Jenkinsfile declarative for later phases.
```

If you did not change tracked files, you do not need a commit. Do not make an empty one.

## Next-phase prerequisites

You can tell a validator failure from a step failure by where it sits in the log. Phase 05 adds parallel branches, timeouts, and retries on top of that.
