# GitHub integration

Configure this by hand in Phase 06. This repository does not create a GitHub App, a token, or a webhook.

## Localhost cannot receive webhooks

GitHub sends webhooks as HTTPS requests to a URL it can route to. `http://127.0.0.1:8080` is your workstation, not a GitHub-reachable address. No delivery will arrive. That is expected.

Do not start ngrok, Cloudflare Tunnel, smee.io, or a router port-forward to paper over it. Those publish your admin UI, or a path to it, beyond the lab boundary.

## Safe local strategy

1. Create a **private** GitHub repository. Do not make the lab public.
2. Store the GitHub credential in Jenkins, not in Git.
3. Create a Multibranch Pipeline job that uses GitHub Branch Source.
4. After you push, open the job and choose **Scan Repository Now**.

That scan is Jenkins calling GitHub (outbound HTTPS). It is not GitHub calling Jenkins.

Manual indexing and webhook delivery are different:

| Mechanism | Direction | This lab |
| --- | --- | --- |
| Scan Repository Now | You, or a timer, start a scan. Jenkins connects outbound. | Default |
| `pollSCM` | Jenkins polls on a schedule, still outbound | Optional, after you understand scans |
| Webhook | GitHub connects inbound to Jenkins | Documented only. Not used against localhost |

`pollSCM('H/15 * * * *')` in a multibranch job is a later optimization. `H` spreads the minute so every job does not poll at the same second. Polling does not require a public Jenkins.

If you later have a private HTTPS endpoint that already reaches this controller, you can add a webhook there. The webhook secret is a Jenkins credential. The path is the one the GitHub Branch Source plugin shows on the job. Until that endpoint exists, leave the webhook unset and keep scanning by hand.

## Prefer a GitHub App

A GitHub App is installed on your account or organization and limited to this repository.

Typical permissions for this lab:

| Permission | Access | Why |
| --- | --- | --- |
| Contents | Read | Clone the repository |
| Metadata | Read | Required by GitHub for Apps |
| Pull requests | Read | Discover pull requests |
| Commit statuses | Read and write | Report build results |

You do not need Administration on the repository for this lab. Webhook permission can stay off while you are scanning manually. If you later enable a webhook, add the webhook permission and a webhook secret.

In Jenkins, create a credential of kind **GitHub App** (provided by the GitHub Branch Source plugin). You will need the App ID and the private key. Generate the key in GitHub's UI and paste it into Jenkins. Do not commit the `.pem` file. `.gitignore` ignores `*.pem`.

Official references: [Creating GitHub Apps](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps), [GitHub Branch Source](https://plugins.jenkins.io/github-branch-source/).

## Fine-grained PAT as the alternative

A fine-grained personal access token is a user token. Prefer an App so the credential is not tied to your daily login. If you use a PAT:

- Resource owner: you
- Repository access: only the lab repository
- Contents: Read
- Metadata: Read
- Pull requests: Read
- Commit statuses: Read and write, if Jenkins should report status

Do not grant Administration. A classic PAT with the `repo` scope also works and is broader than this lab needs. Jenkins stores it as a username-and-password credential: the username is your GitHub login, the password is the token. The token starts with a prefix GitHub documents. If you see that prefix in a file under this repo, revoke the token.

[Managing personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

## Branch discovery

On the multibranch job, discover the default branch and pull requests from origin. Leave fork discovery off until [untrusted pull requests](../security/untrusted-pull-requests.md) is a decision you have written down.

The Jenkinsfile that runs is the repository root `Jenkinsfile`, unless you change Script Path. Files under `pipelines/` are examples.

## Build status and branch protection

After a build, open the commit on GitHub. If the credential can write statuses, you will see a status context. Copy that exact name into branch protection as a required check. Do not invent the string. Common historical names are easy to get wrong for a given plugin version.

Branch protection for a private personal repo: require a pull request and require the status check you copied. You can still merge your own pull request as the repository admin. The point is to see the check, not to lock yourself out.

[About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

## Webhook troubleshooting, for when you are not on localhost

GitHub's webhook delivery log shows the response code, the duration, and the payload id. A connection error means GitHub could not open the URL. A 403 often means a missing crumb or a rejected webhook secret. A 404 means the URL path is not the one the plugin registered. A 200 with no new build means the event did not match a branch the job discovers.

On this lab, the delivery log stays empty because you do not configure the webhook. An empty delivery log is not a Jenkins outage.

## Security boundary

The controller stays on `127.0.0.1`. Outbound clones are the integration. Review [untrusted pull requests](../security/untrusted-pull-requests.md) before you build a pull request from a fork.
