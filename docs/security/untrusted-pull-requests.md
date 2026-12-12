# Untrusted pull requests

A pull request is someone else's commit until you merge it. On a personal lab the "someone else" may be you on a branch. Practice the restriction anyway. The habit is the point.

## What "Trust nobody" means

The GitHub Branch Source plugin can build a Jenkinsfile taken from the pull request head, or it can ignore that file and use the Jenkinsfile already on the target branch. The trust setting controls that choice.

In current plugin releases the trust values include Nobody, Contributors, and Everyone. The labels in your UI are authoritative. Pick the value whose help text says the Jenkinsfile from the untrusted change is not used. That is usually **Nobody**.

Documentation: [Multibranch Pipeline](https://www.jenkins.io/doc/book/pipeline/multibranch/) and the [GitHub Branch Source plugin](https://plugins.jenkins.io/github-branch-source/).

Trust nobody does **not** skip the pull request. Jenkins still checks out the proposed code and runs the trusted Jenkinsfile against it. Tests from the pull request execute on the agent. A test is a program.

## What to combine with it

- Run pull-request builds on the `linux` label after Phase 02. That agent has no Docker socket and no Docker client.
- Do not let a Jenkinsfile in a pull request select the `image-build` label. With trust nobody, the trusted Jenkinsfile on the target branch is the one that chooses the agent. Keep that file on `linux` for tests. The image-build stage in `pipelines/deployment/Jenkinsfile` is not the root pipeline, and it is gated by `ALLOW_LAB_IMAGE_BUILD`.
- Do not store deploy credentials in the multibranch folder.
- Do not enable "build pull requests from forks" with trust set to Everyone.
- Require a human to merge. Jenkins does not merge in this lab.

## Forks and origin

Discover pull requests from your own branches first. Add fork discovery only after you can say which trust value is selected and which credentials the job can bind. A fork pull request plus a trusted Jenkinsfile still runs the fork's test code.

## Status checks

A required status check tells GitHub to refuse a merge until the named check passes. It does not review the Jenkinsfile for you. Set the check name from the status GitHub actually shows, after one successful notification. Guessing the context string creates a branch protection rule that nothing will ever satisfy.
