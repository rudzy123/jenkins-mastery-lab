# Phase 09: Groovy shared libraries

You load this repository's `vars/` as an untrusted folder library and call the steps that are already written.

## Learning objectives

- Configure a folder-scoped library without making it a trusted global library.
- Call `notify`, `qualityCheck`, `runTests`, and `buildMetadata`.
- Explain sandbox rejection and what you will not approve.
- Pin a library version with a Git tag and say what that tag means.

## Prerequisites

Phase 08's pipeline is green. Read `docs/architecture/shared-library.md` and [Shared libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/).

## Concepts

`vars/notify.groovy` defines a step `notify`. Jenkins loads it when a job asks for the library. `src/` is for classes. `resources/` is for files read with `libraryResource`.

**Trusted** means the library runs outside the Groovy sandbox. Global libraries configured by an administrator are trusted. **Untrusted** means the sandbox is on. Folder libraries default to untrusted. This lab stays there. The steps in `vars/` were written to call Pipeline steps only, which the sandbox allows.

`runTests` accepts `unit`, `integration`, or `all`. Anything else fails before `sh`. `archiveBuild` accepts one file name under `reports/` and rejects globs. Those checks are for accidents. A pipeline author can still call `sh` directly. Do not describe them as a security boundary.

`buildInfoFromClass` may be rejected by the sandbox. That rejection is a successful observation. Use `buildMetadata` for the real metadata file.

There is no Gradle test for the library in `make test`. The testing strategy is described in the architecture doc: Jenkins Pipeline Unit later, structure checks now.

## Architecture context

Configure the library on a folder, retrieval Modern SCM, Git URL `file:///lab` or your private GitHub URL. Default version: the branch you are on. Name: `taskflow-lab`. Do not tick a box that trusts the library or disables the sandbox.

The root `Jenkinsfile` does not load the library until you add the annotation. Add it on a branch so you can remove it if the folder configuration is wrong. A missing library fails at the start. That is configuration.

## Practical exercises

1. Create or reuse a folder and attach the library as the architecture doc describes. Do not add it under Manage Jenkins as a global trusted library.
2. In a branch Jenkinsfile, after the virtualenv exists, call:

```groovy
@Library('taskflow-lab') _
notify('STARTED')
qualityCheck()
runTests('unit')
buildMetadata()
notify('SUCCESS')
```

Place `notify('SUCCESS')` where it runs only on success, or you will report success after a failure. `post { success { notify('SUCCESS') } }` is the honest place. `post { failure { notify('FAILURE') } }` needs the library loaded at the top so `post` can see the step.

3. Build. Open the archived `reports/build-metadata.txt`.
4. Call `runTests('not-a-suite')` in a throwaway job. Read the error. It should name the allowlist and not run pytest.
5. Call `buildInfoFromClass` once. If the sandbox rejects the constructor, copy the signature name into your notes and **do not approve** it if you are unsure. Do not approve `java.io.File` or `jenkins.model.Jenkins`. Then call `buildMetadata` and move on.
6. Tag `lib-v1` on a commit where the steps work. Point `@Library('taskflow-lab@lib-v1')` at it and scan or build. Predict what happens if you change `notify.groovy` on the branch without moving the tag.

## Commands

```bash
git tag lib-v1
git push origin lib-v1
```

Push only if Phase 06's private remote exists and you intend to. A local tag is enough for `file:///lab`.

`make validate` checks that `def call` exists. It does not execute Groovy.

## Expected outputs

The log contains `TaskFlow STARTED:` and, on success, `TaskFlow SUCCESS:` with the job name and build number. No mail is sent. The lab has no SMTP server.

`build-metadata.txt` on the build page contains the job name and build number. `git=@GIT_COMMIT@` should have been replaced. If the line still contains `@GIT_COMMIT@`, `env.GIT_COMMIT` was null and the step substituted `unknown`, or the replace did not run. `unknown` is a valid outcome for a job that did not record a commit. Write which one you saw.

`runTests('not-a-suite')` fails with `runTests: suite must be unit, integration, or all`.

A sandbox rejection names a script signature and offers an admin approval screen. Cancelling that screen is an acceptable result for the class experiment.

## Troubleshooting

`No such library` or `Library taskflow-lab not found`: folder configuration, name mismatch, or the job is not inside the folder. Configuration failure.

`libraryResource` cannot find the template: the resources path does not match `resources/org/taskflow/jenkins/metadata.template.txt`, or the checkout of the library revision is old. Rebuild after you confirm the file is on the revision named in `@Library`.

Sandbox error on `sh`: the step is usually allowed. A rejection of `sh` means the sandbox baseline on your controller was tightened or the call is a different method. Read the signature. Do not approve a signature that includes a string you do not control.

## Common mistakes

- Global trusted library "because the sandbox was annoying".
- Approving a stack of signatures until the experiment goes green.
- `notify('SUCCESS')` as the first step, before tests.
- Assuming `@Library` without the underscore compiles. The annotation result must be used or assigned to `_`.

## Security considerations

A trusted library can read the controller's secrets and files. Folder scope plus the sandbox is how this phase avoids that.

The library is in the same repo as the application. A pull request can change `vars/` and the Jenkinsfile together. With trust nobody, the Jenkinsfile from the target branch is used, but if that trusted file loads the library from the PR revision (`@Library('taskflow-lab@${branch}')` style), you can still execute PR library code. Pin the library to a tag on the trusted default branch for any job that builds pull requests. Write that down. It is the important security point of putting both trees in one repo.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. Why are global shared libraries trusted?
2. Why do the lab's `vars` steps avoid `new File` and `Jenkins.get`?
3. What is the cost of approving a script signature for a Jenkins core method?

## Hands-on challenge

Add a `vars` step that echoes the agent label, using `env.NODE_NAME`, without taking a free-form shell argument. Load it from the folder library. If you want a Pipeline Unit test, keep it optional and do not claim `make test` ran it.

## Verification criteria

- The library is folder-scoped and untrusted.
- A build log shows `notify` and an archived metadata file.
- The allowlist failure was observed.
- You can say what you did with the `buildInfoFromClass` approval dialog.
- Pull-request jobs, if any, do not float onto an unpinned library revision from the PR.

## Completion checklist

- [ ] Folder library configured
- [ ] `notify`, `qualityCheck` or `runTests`, and `buildMetadata` executed
- [ ] Bad suite name rejected
- [ ] Sandbox decision recorded
- [ ] `lib-v1` tag created
- [ ] `CURRENT_PHASE` set to `10`

## Suggested Git commit message

```text
Load the TaskFlow folder library from the pipeline.

Keep the library untrusted and pin a tag for steps that pull requests should not rewrite.
```

## Next-phase prerequisites

Library loads. The agent is still the only build node. Phase 10 adds an opt-in Docker daemon. Read `docs/security/lab-boundaries.md` and `docs/operations/artifacts-and-containers.md` before `make up-image-build`.
