# Credentials

Jenkins credentials are stored in the controller's credential store, encrypted with the instance key in Jenkins home. They are not files in Git.

Reference: [Using credentials](https://www.jenkins.io/doc/book/using/using-credentials/).

## Kinds this lab uses

| Kind | Plugin that provides it | Lab use |
| --- | --- | --- |
| Secret text | plain-credentials, used with credentials-binding | A dummy token in Phase 07 |
| Username with password | credentials | Git HTTPS, if you choose a PAT instead of a GitHub App |
| SSH private key | ssh-credentials | Optional later Git SSH. Generate the key outside the repo. |
| GitHub App | github-branch-source | Preferred GitHub authentication in Phase 06 |

Create them in the Jenkins UI. Scope them to the folder that needs them when you have a folder. A global credential is visible to every job.

## Binding

`pipelines/security/Jenkinsfile` shows the pattern. The id `taskflow-lab-token` is a name, not a secret.

```groovy
withCredentials([string(credentialsId: 'taskflow-lab-token', variable: 'TASKFLOW_TOKEN')]) {
    sh '''
        test -n "$TASKFLOW_TOKEN"
        echo "taskflow-lab-token is bound and was not printed"
    '''
}
```

The Groovy string is single-quoted, so Groovy does not substitute the secret. The shell reads `$TASKFLOW_TOKEN` from the environment. Jenkins tries to mask the exact secret string in the log.

## Masking limitations

Masking searches the log for the exact credential bytes and replaces those occurrences. It fails when the pipeline transforms the secret before it is printed:

- Groovy interpolation, `"echo ${TASKFLOW_TOKEN}"`, puts the secret in the string before the shell step's masker sees the process output in the way people expect. Use shell expansion.
- Printing a prefix, a hash, or Base64 of the secret does not match the stored value, so the masker leaves it.
- Splitting the secret across two echo statements can leak both halves.
- A secret that is a common word will mask that word everywhere, which hides useful log lines and still does not make the secret safe to print.

Masking is a log filter. It is not encryption and it is not authorization. The insecure forms are written out in [insecure examples](insecure-examples.md). Do not turn them into a job.

## Scope

| Scope | Who can bind it |
| --- | --- |
| Global | Any job on the controller |
| Folder | Jobs in that folder |
| User | That user, which is the wrong place for a pipeline credential |

Pull-request jobs must not bind deploy credentials. Put deploy credentials on a folder that only the protected main branch job can see.

## Environment variables

`environment { APP_ENV = 'lab' }` is not a credential. It is plain text in the Jenkinsfile and in the build environment. Do not put tokens there. Anyone who can read the Jenkinsfile or the process environment can read it. `withCredentials` injects the variable only for that block and attempts to mask it.

## GitHub App and PAT

Do not generate either in this repository. Phase 06 and [GitHub integration](../operations/github-integration.md) list the permissions. The private key is pasted into the Jenkins credential screen once. If it lands in a shell history or a chat log, revoke it at GitHub and create a new key.
