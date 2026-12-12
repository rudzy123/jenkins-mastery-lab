# Configuration as Code

`jenkins.yaml` is mounted into the controller at `/var/jenkins_casc/jenkins.yaml`.

Jenkins Configuration as Code applies it on startup. The admin password comes from `JENKINS_ADMIN_PASSWORD` in the project `.env` file. The YAML committed here has the variable reference, not the password.

The `linux-agent` node is declared here so the controller can create its inbound secret on first boot. The secret is stored in the Jenkins home volume. Copy it into `infrastructure/secrets/jenkins-agent-secret` during Phase 02. Do not commit that file.

Phase 02 changes `numExecutors` on the controller to `0` after the agent is connected. Leave it at `2` until that exercise, or the first pipeline has nowhere to run.

If a restart fails while applying this file, the controller should stop rather than come up without authentication. The check lives in `infrastructure/jenkins/init.groovy.d/01-require-security.groovy`. The image copies that script into Jenkins home from `/usr/share/jenkins/ref` the first time the home volume is created. Later edits to the script are not copied over an existing volume. Recovery steps are in [RBAC recovery](../../../docs/security/rbac-recovery.md).
