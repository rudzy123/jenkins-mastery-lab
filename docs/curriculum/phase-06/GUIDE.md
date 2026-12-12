# Phase 06: GitHub and multibranch pipelines

You connect a private GitHub repository with outbound HTTPS and manual scans. You do not open Jenkins to the internet.

## Learning objectives

- Choose a GitHub App or explain a fine-grained PAT as the narrower alternative to a classic token.
- Create a multibranch job and discover a branch by scanning.
- Explain why a webhook delivery log stays empty for this lab.
- Set branch protection using the status name GitHub actually shows.
- Select a trust setting that does not run a pull request's Jenkinsfile.

## Prerequisites

Phase 05 complete. A private GitHub account you can create a repository in. `gh` is optional. No token is stored in this repo.

## Concepts

**Multibranch Pipeline** creates one child job per branch or pull request it discovers. Each child runs the Jenkinsfile from the trusted revision. **Scan Repository Now** asks Jenkins to list branches and pull requests. That call leaves your machine toward GitHub.

A **webhook** is GitHub calling your Jenkins. GitHub cannot call `127.0.0.1`. The lab's strategy is the scan, not a tunnel.

A **GitHub App** is a first-class integration you install on one repository. A **fine-grained PAT** is a user token with a permission list. A **classic PAT** with the `repo` scope is broader. Prefer the App.

**Trust nobody** (wording in the plugin UI may vary) means the Jenkinsfile from the target branch is the one that runs for a pull request, not the Jenkinsfile proposed by the PR. Tests from the PR still run. Read `docs/security/untrusted-pull-requests.md` before you change that.

## Architecture context

The controller has outbound NAT from the Compose network. It does not have an inbound route from GitHub. The credential lives in Jenkins. The clone URL becomes the job's SCM. `file:///lab` can remain for the local `taskflow` job. Add a new multibranch job for GitHub so you do not destroy the local job.

`pipelines/multibranch/Jenkinsfile` shows `changeRequest()` and a deploy gate. The job uses the root `Jenkinsfile` unless you set Script Path. Leave Script Path as `Jenkinsfile` so pull requests run the pipeline you have been fixing.

## Practical exercises

1. Read `docs/operations/github-integration.md` completely.
2. Create a private repository. Push your lab branch. Do not make it public.
3. Create the GitHub credential in Jenkins using the permission table in that document. Prefer an App. If you use a PAT, record which permissions you granted and why each was needed.
4. Create a Multibranch Pipeline named `taskflow-gh`. Discover branches and origin pull requests. Trust: the nobody-style setting. Fork discovery: off.
5. Scan now. Predict whether a webhook delivery appears. Open GitHub's webhook page only if you added a webhook. You should not have added one.
6. Open a pull request with a trivial README change. Scan again. Confirm a PR build appears.
7. If a commit status appears on GitHub, copy its exact context name into branch protection. If it does not appear, write the failure class and the credential permission you think is missing. Do not invent a context name to make the protection rule "look right".
8. Read `pipelines/multibranch/Jenkinsfile` and say which stages would be skipped on a pull request and which on a non-multibranch job.

## Commands

Pushing is your action, from your clone, after you add the remote yourself:

```bash
git remote add origin git@github.com:YOUR_ACCOUNT/YOUR_PRIVATE_REPO.git
git push -u origin HEAD
```

SSH or HTTPS both work. HTTPS needs the credential on the Jenkins side for Jenkins' clone, and on your laptop for your push. They are separate.

In Jenkins: Scan Repository Now. There is no `make` target that talks to GitHub. The scaffold does not call the GitHub API.

## Expected outputs

The scan log lists the default branch. A child job appears under `taskflow-gh`. Its first build checks out from GitHub, not from `file:///lab`. The console `git` remote shows GitHub.

No webhook delivery is present. That is the expected infrastructure boundary, not a missed configuration, as long as you did not configure a webhook URL.

A pull request build runs the trusted Jenkinsfile. If you set trust to Everyone as an experiment, change it back before the phase ends and write what risk you turned on.

Branch protection shows the required check only if you pasted the name from a real status. A protection rule with a guessed name never goes green. That is a GitHub configuration failure.

## Troubleshooting

`Authentication failed` during fetch: credential id, username, or token permissions. Credential failure. The tests did not run.

Scan finds no branches: wrong repository, or the credential cannot read Contents. Also check the include/exclude filters if you set any. Leave filters empty in this phase.

Status missing on the commit: Commit statuses permission, or the plugin did not get far enough to notify. Read the end of the build log for a GitHub status error. Do not install the GitHub Checks plugin to chase a feature this lab did not configure.

Webhook delivery fails or you feel forced to install a tunnel: stop. Re-read the operations doc. Use Scan Now.

## Common mistakes

- Public repository "so webhooks are easier".
- Classic PAT with every scope.
- Committing the App private key next to `jenkins.yaml`.
- Required status check name typed from a blog post.
- Trust set to Everyone and a pull request that changes the Jenkinsfile to `echo` the credential environment.

## Security considerations

Keep the controller on localhost. Outbound clone is the integration.

Pull-request builds execute tests. They run on `linux` if the trusted Jenkinsfile says so. Do not add a Docker socket to that agent in this phase.

Do not grant anonymous Read so you can "see the status". GitHub status is written by the credential, not by an anonymous browser.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. Why can't GitHub deliver a webhook to this Jenkins by default?
2. What is the difference between Scan Repository Now and a webhook?
3. What does the nobody-style trust setting change about the Jenkinsfile used for a fork or pull request?

## Hands-on challenge

Write a small table in your evidence note: App versus fine-grained PAT versus classic PAT, with one row for "what you must rotate if a laptop is lost". Do not include token values.

## Verification criteria

- Private repository, credential stored only in Jenkins.
- A scan log you can quote.
- A pull request build exists.
- You can say whether a commit status appeared, and the exact context if it did.
- No tunnel process is running for this lab.

## Completion checklist

- [ ] Operations doc read
- [ ] Private repo pushed
- [ ] Credential created without committing it
- [ ] Multibranch scan observed
- [ ] Pull request build observed
- [ ] Trust setting recorded
- [ ] `CURRENT_PHASE` set to `07`

## Suggested Git commit message

```text
Note the GitHub multibranch scan path for TaskFlow.

Keep webhook delivery manual and leave the controller on localhost.
```

Commit documentation or Jenkinsfile trust comments only. Never commit a token or a `.pem`.

## Next-phase prerequisites

You have a multibranch job and you know where credentials are stored. Phase 07 restricts a second user and binds a dummy secret. Read `docs/security/credentials.md` and `docs/security/rbac-recovery.md` first.
