# Failure classes

Read the console log from the top. The last lines are often cleanup after the real error.

## Configuration failure

Jenkins is up, and a setting is wrong or incomplete. Examples: CasC rejects `jenkins.yaml`, the job's Script Path does not exist, a shared library name does not match the folder configuration, a parameter is missing on the first run.

Clues: the message names a file, a job field, or "Configuration as Code". The application tests have not started. Fix the setting and restart or replay. Do not rewrite the application.

## Infrastructure failure

The process you need is not running or cannot be reached. Examples: the Docker daemon is stopped, the controller container is OOM-killed (exit 137), DNS `jenkins` does not resolve because the agent is on the wrong network, disk is full, `file:///lab` is not mounted.

Clues: `make status` shows no container, or `docker inspect` shows OOMKilled, or the log says "connection refused" before any stage. Fix the platform. Do not change the test assertion to get past it.

## Pipeline syntax failure

The Jenkinsfile is not a valid pipeline. Declarative validation fails before stages run. Scripted Groovy can also fail to compile.

Clues: "WorkflowScript: unexpected token", "Expected a stage", "Not a valid section definition". No `pytest` line appears. Fix the Jenkinsfile. This is not a test failure.

A balanced-brace check in `make validate` is not this class. Only Jenkins can report Pipeline syntax.

## Application test failure

The pipeline started pytest or the app, and an assertion failed.

Clues: `FAILURES`, `AssertionError`, a JUnit row named after a test. The stage is Unit test or Integration test. Ruff is not this class. A Ruff error is a lint failure, which Phase 08 treats as a quality-gate failure next to tests. Both are application feedback. Neither means Jenkins is down.

## Credential failure

A step asked Jenkins for a credential id that does not exist, is out of scope, or was denied.

Clues: "Could not find credentials", "credentialsId", the id you typed. The secret value should not appear. If the value appears, treat it as leaked, rotate it, and read [credentials](../security/credentials.md). Creating the credential is the fix. Printing it is not.

## Agent failure

The build needs an executor it cannot get, or the agent process cannot connect.

Clues: "Still waiting to schedule task", "There are no nodes with the label", the node page says offline, the agent log says the secret was rejected or the WebSocket failed. A wrong label is an agent failure even though the Jenkinsfile text is the thing you edit. The application did not fail.

## GitHub integration failure

GitHub and Jenkins disagree about the repository, the credential, the webhook, or the status check.

Clues: "Authentication failed" during fetch, a scan that finds no branches, a webhook delivery that never arrives, a status check name that does not match branch protection. Localhost not receiving a webhook is expected in this lab. That expected gap is documented in [GitHub integration](../operations/github-integration.md). Do not "fix" it with a public tunnel.

## How to practice

Phase 11's `docs/curriculum/phase-11/broken/` directory contains one file per class for syntax, agent label, credential id, and a bad CasC snippet. The application-test and infrastructure cases are exercises in Phases 00 and 08, because those need a real pytest run or a stopped daemon.
