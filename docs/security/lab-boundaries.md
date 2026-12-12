# Lab security boundaries

The default lab is a single-user Jenkins on loopback. It is not safe to expose to a network, and it is not a multi-tenant CI system.

## What the default Compose file does

- Publishes the controller on `127.0.0.1:8080` only.
- Does not publish an inbound agent TCP port. Agents use WebSocket to port 8080 on the Compose network.
- Does not mount the host Docker socket.
- Does not set `privileged` on the controller, the linux agent, or staging.
- Starts only the controller from `make up`.
- Disables signup and grants Administer only to `admin`.
- Skips the setup wizard because CasC supplies that security realm. `infrastructure/jenkins/init.groovy.d/01-require-security.groovy` applies CasC and aborts startup if security is off or the authorization strategy is unsecured. If that script ever races ahead of CasC on a future Jenkins version, startup fails closed. Read the log before you remove the script.

## What you must not add

- A bind of `0.0.0.0:8080` or a reverse proxy that is reachable beyond your machine, unless you have a real authentication review that this lab does not include.
- Anonymous Read "so GitHub can see Jenkins". GitHub does not need to browse the UI.
- The host Docker socket on the controller. Anyone who can change a Jenkinsfile could then control the host daemon.
- A public tunnel (ngrok, Cloudflare Tunnel, smee.io, a port forward on your router) created to receive webhooks. Phase 06 explains the local alternative.

## Image builds

`infrastructure/docker-compose.image-build.yml` is the isolated strategy for `docker build`:

| Control | What it gives you | What it does not give you |
| --- | --- | --- |
| Separate Compose file, not loaded by `make up` | The daemon is absent until you opt in | A forgotten shell session can still start it |
| Privileged DinD | Nested containers work on typical Ubuntu kernels | The container is root-equivalent on the host |
| Unencrypted TCP on the `image_build` network | Simple `DOCKER_HOST` for the lab | Any container on that network controls the daemon |
| Controller is not on `image_build` | A normal pipeline on the controller cannot open port 2375 | A pipeline on the image-build agent can |
| No published host port | Other machines cannot connect to 2375 | Local containers still can |
| Separate agent label | You can keep pull requests on `linux` | A Jenkinsfile that selects `image-build` bypasses that if the job is allowed to choose labels |

`make up-image-build` exits unless `I_UNDERSTAND_LAB_DIND=yes`. That variable is a speed bump, not a security control.

Rootless DinD (`docker:29.10.2-dind-rootless`) removes the privileged flag in some setups and still fails when the host blocks user namespaces or AppArmor. Treat a switch to rootless as an experiment: record the daemon log, and do not flip the privileged flag on just to get a green build without writing down why.

Untrusted pull requests run application code. "Trust nobody" stops them from replacing the Jenkinsfile. It does not stop a malicious test from using whatever the agent can use. The `linux` agent has no Docker client and no Docker socket. Do not add either. Do not put deploy credentials in a folder that pull-request builds can read.

## Controller executors

Phase 01 leaves two executors on the built-in node so the first pipeline runs before the agent secret exists. A pipeline on the controller can read `JENKINS_HOME`, including encrypted secrets if the pipeline is trusted enough to touch the filesystem. Phase 02 sets `numExecutors` to `0`. Do not put that change off once the agent is online.

## Plugins

Install only plugins listed in `plugins.txt` until you can explain the new one. Freeze versions after the first build. A plugin is code running as the controller.
