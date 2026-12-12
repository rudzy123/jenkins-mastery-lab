# Local secrets

This directory is for secrets created at runtime. The repository tracks this README only.

Do not commit secret files. `.gitignore` ignores the filenames below.

## `jenkins-agent-secret`

Created during the Phase 02 operator checkpoint.

1. Start the controller with `make up`.
2. Open the `linux-agent` node in Jenkins and copy its inbound secret.
3. Create this file with the secret as the only line:

```bash
install -m 600 /dev/null infrastructure/secrets/jenkins-agent-secret
```

Then paste the secret with an editor, not `echo`, so it does not land in shell history.

The agent container reads it with Remoting's `-secret @file` form. It is not passed as `JENKINS_SECRET`, which the upstream entrypoint would otherwise place on the process command line.

The file must be readable by uid 1000, the `jenkins` user inside the agent image. If your host account is uid 1000, mode 600 is enough. If the agent log says the secret file cannot be read, change the owner to uid 1000 and keep mode 600. Do not chmod the file to 644 to get past the error.

## `image-build-agent-secret`

Same pattern, for the separate `image-build-agent` node you create in Phase 10. Untrusted pull requests must not run on that node.

After `make reset-lab`, both secrets are invalid because the controller identity changed. Read the new secrets from the UI. The reset script does not delete these files, so replace their contents.
