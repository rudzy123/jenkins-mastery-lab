# Phase 07: Security, credentials, and RBAC

You bind a secret, watch the masker miss a transformed value in documentation only, and add a user who cannot administer Jenkins.

## Learning objectives

- Explain authentication versus authorization.
- Add a developer user with less than Administer, in CasC, and prove a denial.
- Bind a secret text credential without printing it.
- Describe masking limits and credential scope.
- Practice the recovery procedure before you need it.

## Prerequisites

Phase 06's controller is one you can still log in to as `admin`. Read `docs/security/rbac-recovery.md`, `docs/security/credentials.md`, and `docs/security/insecure-examples.md`.

## Concepts

**Authentication** is who you are. The lab uses Jenkins' own user database. Signup is off. **Authorization** is what that identity may do. The baseline is matrix authorization: `admin` has Overall/Administer, and nobody else is listed.

**Role-based access control** groups permissions into roles. The `role-strategy` plugin is installed and is not the active strategy. You may either extend the matrix with a `developer` user or switch the YAML to the role strategy. Extending the matrix is the smaller change and is enough to learn least privilege. If you switch strategies, do it in `jenkins.yaml`, restart, and be ready to restore the file from Git.

A **credential** has an id, a scope, and a secret. `withCredentials` injects it for one block. The secure Jenkinsfile is `pipelines/security/Jenkinsfile`.

**Least privilege** means the developer can build `taskflow` and cannot edit CasC, install plugins, or open the script console.

## Architecture context

Authorization in the YAML is reapplied on startup. A UI-only change disappears at the next `make up`. Put the developer in the YAML if you want to keep them.

Folder scope for credentials matters when the multibranch job and a future deploy job must not see the same secrets. Create a folder `deploy` later for Phase 10 credentials. In this phase a global dummy token is acceptable only because you are the only human and the token is fake. Write that limitation in your notes.

## Practical exercises

1. Recovery drill, before any new user: introduce a YAML indentation error, `make down`, `make up`, confirm startup fails, `git checkout -- infrastructure/jenkins/casc/jenkins.yaml`, start again, sign in. Classify that failure.
2. Add a `developer` user. Password from a new `.env` variable is a problem: `scripts/lib.sh` only allows `JENKINS_ADMIN_PASSWORD`. Set the developer password in the Jenkins UI after the user exists, or extend the lab scripts in a reviewed change so a second variable is allowed. Do not commit the password. Give the user Overall/Read, Job/Read, Job/Build, and View/Read if views exist. Do not give Overall/Administer, Job/Configure, or credentials administer permissions.
3. Sign in as `developer` in a private window. Try to open Manage Jenkins and try to build `taskflow`. Record both results.
4. As `admin`, create secret text id `taskflow-lab-token` with a value you can recognize and can throw away. Run `pipelines/security/Jenkinsfile` via a throwaway job. Confirm the log contains `taskflow-lab-token is bound and was not printed` and does not contain the value.
5. Read the insecure examples. In writing, predict whether a Base64 echo would be masked. Do not run those examples.
6. Move the credential to a folder if you already have one, and confirm a job outside the folder cannot resolve the id. That error is a credential failure.

## Commands

```bash
git checkout -- infrastructure/jenkins/casc/jenkins.yaml
make up
```

Use the checkout only to undo your deliberate breakage. Do not checkout over a developer block you meant to keep. Commit the developer block first if you want Git to remember it, without the password inline. If the password must be in YAML for CasC, inject it from the environment the way the admin password is injected, and extend `load_env` to allow that variable name only. A hardcoded password in YAML is a failed phase even if the user works.

The secure job uses the pipeline in `pipelines/security/Jenkinsfile`.

## Expected outputs

The broken YAML prevents a healthy login. The restored YAML allows `admin` in again.

`developer` can start a build if you granted Job/Build, and receives an access denied page for plugin management.

The secure job is successful and the token characters are absent from the log. If the id is wrong, the log names the missing id and pytest does not run.

## Troubleshooting

You cannot log in after the experiment: follow `docs/security/rbac-recovery.md`. Do not disable security.

`developer` can still administer: the matrix still grants Administer to `authenticated`, or you granted too much. The baseline file does not grant `authenticated` anything. If you added that group, remove it.

Credential not found: scope or id mismatch. Credential failure. Create it in the scope the job can read.

The startup check refuses the controller: you left `anonymous` or an unsecured strategy in the YAML. The check is doing its job.

## Common mistakes

- Granting Overall/Administer to `authenticated` so the new user "can see jobs".
- Putting the token in the `environment` block because binding felt verbose.
- Running the Base64 example "once" and leaving the value in the build log. Rotate the dummy token and delete the build.
- Editing authorization only in the UI and losing it on restart, then thinking Jenkins dropped your users at random.

## Security considerations

Script console and plugin installation stay with `admin`. Approving sandbox scripts is an admin action. `developer` should not have it.

Dummy tokens still get pasted into screenshots. Crop the credential page. Evidence files are gitignored when named `*.local.md` under `verification/evidence/`.

Agent isolation from Phase 02 still matters: a developer who can only build still triggers whatever the Jenkinsfile runs. Review Jenkinsfiles as code.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. Why is Groovy interpolation of a secret worse than letting the shell read `$TASKFLOW_TOKEN`?
2. What does log masking actually compare against the console text?
3. How do you recover when a CasC authorization edit will not boot?

## Hands-on challenge

Add a folder credential and a global credential with different ids. As `developer`, determine which bind works from a job in that folder and from a job at the root. Write the matrix of outcomes. Do not give `developer` permission to read the credential value through the UI.

## Verification criteria

- Recovery drill succeeded once.
- A non-admin user is demonstrated with one allowed action and one denied action.
- The secure pipeline log is free of the token.
- You did not execute the insecure examples.
- `jenkins.yaml` in Git has no literal password.

## Completion checklist

- [ ] Recovery drill done
- [ ] Developer permissions listed in the evidence note
- [ ] Secure bind observed
- [ ] Masking limits described in your own words
- [ ] `CURRENT_PHASE` set to `08`

## Suggested Git commit message

```text
Grant the lab developer user least-privilege matrix access.

Keep the admin password in the environment and leave insecure credential examples unrun.
```

## Next-phase prerequisites

You can sign in as `admin`. The root pipeline still runs. Phase 08 uses failures you can read. It does not need the developer account, but you should not have locked `admin` out.
