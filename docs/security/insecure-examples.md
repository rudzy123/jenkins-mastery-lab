# Insecure examples

These patterns are educational. Do not create a job from them. Do not remove the comments and run them. They are not named `Jenkinsfile` and nothing in Compose or multibranch points at this file.

The secure counterpart is `pipelines/security/Jenkinsfile`.

## INSECURE: Groovy interpolates the secret

```groovy
// EDUCATIONAL INSECURE EXAMPLE. DO NOT EXECUTE.
// withCredentials([string(credentialsId: 'taskflow-lab-token', variable: 'TASKFLOW_TOKEN')]) {
//     sh "echo the token is ${TASKFLOW_TOKEN}"
// }
```

The double-quoted Groovy string inserts the secret before `sh` runs. The console log and the process list can show it. Masking often does not repair that.

## INSECURE: print a transformed secret

```groovy
// EDUCATIONAL INSECURE EXAMPLE. DO NOT EXECUTE.
// withCredentials([string(credentialsId: 'taskflow-lab-token', variable: 'TASKFLOW_TOKEN')]) {
//     sh 'echo "$TASKFLOW_TOKEN" | base64'
// }
```

Base64 of the secret does not equal the secret, so the masker does not replace it. Anyone who can read the log can decode it.

## INSECURE: credential in the Jenkinsfile environment block

```groovy
// EDUCATIONAL INSECURE EXAMPLE. DO NOT EXECUTE.
// environment {
//     TASKFLOW_TOKEN = 'example-not-a-real-secret'
// }
```

`environment` values are committed and are visible on the build. Even a fake value teaches the wrong store. Use a Jenkins credential.

## INSECURE: anonymous Administer

```yaml
# EDUCATIONAL INSECURE EXAMPLE. DO NOT APPLY.
# jenkins:
#   authorizationStrategy:
#     unsecured: {}
```

This lab's startup check is there to reject that configuration. Do not delete the check.

## SECURE pattern

Bind the credential, keep the Groovy string single-quoted, and do not print the value. Confirm the log contains the fixed sentence from `pipelines/security/Jenkinsfile` and does not contain the token. Then rotate the dummy token if you have any doubt, which is cheap because it is not a real integration secret.
