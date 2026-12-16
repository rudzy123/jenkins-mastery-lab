# First-run startup

## Before `make up`

1. Docker Engine and the Compose v2 plugin work: `docker compose version`.
2. `.env` exists and `JENKINS_ADMIN_PASSWORD` passes the rules in `.env.example`. `scripts/up.sh` refuses the placeholder and refuses passwords shorter than 16 characters or passwords with characters outside letters, digits, `.`, `_`, and `-`.
3. `infrastructure/jenkins/casc/jenkins.yaml` still disables signup and does not mention anonymous. `make up` checks that and stops if it does not.

## What `make up` does

It builds `jenkins-mastery-lab-controller:local` and starts the `jenkins` service. It does not start `jenkins-agent`, `taskflow-staging`, or DinD.

The image build runs `jenkins-plugin-cli`, which needs network access to the Jenkins update center. Plugin versions are whatever the update center serves that day. Freeze them after the first success. See [plugin versions](plugin-versions.md).

## What you should see

- `make up` prints that the login page responded, or it exits 2 and prints logs. Exit 2 is not success.
- [http://127.0.0.1:8080](http://127.0.0.1:8080) shows a login form.
- There is no "Unlock Jenkins" wizard and no "create the first admin user" wizard.
- After login, Manage Jenkins shows the system message from CasC.
- The `linux-agent` node exists and is offline. That is expected until Phase 02.

## Why the wizard is skipped

`JAVA_OPTS` includes `-Djenkins.install.runSetupWizard=false`. Without CasC, that flag can boot Jenkins with no authentication. This lab only skips the wizard because `jenkins.yaml` sets the security realm and `01-require-security.groovy` aborts an unsecured start. Keep those two together.

Compose also sets `-Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true` so the Phase 01 job can use `file:///lab`. Before the container starts, `make up` refreshes `.lab-sha1.git` and mounts it over `/lab/.git`. That is the copy JGit reads when the host repository is SHA-256.

## Files the container sees

| Host path | In container | Notes |
| --- | --- | --- |
| Docker volume `jenkins-mastery-lab_jenkins_home` | `/var/jenkins_home` | Jobs, secrets, build history |
| `infrastructure/jenkins/casc` | `/var/jenkins_casc` | Read-only. Restart reapplies it. |
| Repository root | `/lab` | Read-only Git remote for local jobs. `/lab/.git` is the SHA-1 mirror, not the host `.git`. |

The init script is copied from the image into the home volume on first start. It is not bind-mounted. See [RBAC recovery](../security/rbac-recovery.md) if you need to change it later.

## Operator checkpoint

Stop here until Phase 02. Do not copy the agent secret into Git. Do not start the agent "to see if it works" before you have read the agent page.
