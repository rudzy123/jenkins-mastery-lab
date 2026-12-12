# Cursor instructions for jenkins-mastery-lab

These instructions apply to Cursor and any other coding agent working in this repository. The learner remains responsible for understanding and approving changes.

## Current phase

Read `docs/curriculum/CURRENT_PHASE` before editing. Then read that phase's `GUIDE.md`. Do not implement a later phase. If the learner asks for a later phase, stop and ask them to finish or explicitly skip the current one.

The scaffold stops at Phase 00. Do not start the Jenkins controller unless the learner asks for the Phase 01 startup, and do not mark a later phase complete.

## How to work

1. Read the phase `GUIDE.md`.
2. Inspect the current repository. Do not assume a file matches the guide.
3. Implement only the exercise the learner requested.
4. Run the verification the exercise names. `make test`, `make lint`, and `make validate` do not start Jenkins.
5. Summarize the files you changed.
6. Explain the manual steps that remain, including UI clicks and secrets the learner must create outside Git.
7. Identify anything you could not verify.
8. Stop at the operator checkpoint. Do not continue into the next exercise on your own.

Keep changes small enough to review. Preserve a working controller, the CasC security baseline, and the root `Jenkinsfile` behavior unless the current exercise says to change them.

## Verification

Run the commands. Paste the relevant output. Never fabricate a successful test, a green Jenkins build, or a clean lint run. If Jenkins is not running, say that Pipeline syntax was not validated by Jenkins. A brace check is not Pipeline validation.

If a command fails, show the failure and classify it with [failure classes](docs/troubleshooting/failure-classes.md). Do not weaken a test, skip a stage, or set `allowEmptyResults: true` on the root pipeline to hide it.

## Security

Never silently weaken security. In particular:

- Do not set Jenkins security off, enable signup, or grant anonymous Administer or Read.
- Do not bind Jenkins on `0.0.0.0` or publish port 50000 on the host.
- Do not mount the host Docker socket into the controller or the ordinary `linux` agent.
- Do not start the privileged image-build profile unless the learner has read the tradeoff and set `I_UNDERSTAND_LAB_DIND=yes`.
- Do not create a public tunnel so GitHub can reach localhost.
- Do not create, print, or commit credentials, agent secrets, GitHub private keys, or personal access tokens.
- Do not put a real password in `jenkins.yaml`. The password stays in `.env`.
- Do not approve Groovy sandbox signatures for `Jenkins.get`, `Hudson.instance`, or `java.io.File`.
- Do not run the insecure examples in `docs/security/insecure-examples.md`.
- Do not `git push`, open a pull request, or merge unless the learner explicitly asks.

`make down` must keep Docker volumes. `make reset-lab` deletes only the named lab volumes and only with `CONFIRM_RESET_LAB=delete-jenkins-home`.

## Git

Do not commit `.env`, `infrastructure/secrets/jenkins-agent-secret`, or `infrastructure/secrets/image-build-agent-secret`. Do not commit files under `verification/evidence/` except the tracked template and README. The learner writes evidence locally and redacts secrets before sharing it.

When the learner asks for a commit, use the commit message suggested by the phase guide unless they provide a different one.
