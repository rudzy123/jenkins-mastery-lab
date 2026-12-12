# Agent operator checkpoint

The controller cannot invent a durable agent secret and put it in Git without publishing a credential. You copy the secret once, by hand, from the node page into a gitignored file.

## When

Phase 02, after the controller is up and you can sign in as `admin`.

## Steps

1. Open the `linux-agent` node. Jenkins shows an inbound launch command. The secret is on that page.
2. Create the file without putting the secret on a shell command line:

```bash
install -m 600 /dev/null infrastructure/secrets/jenkins-agent-secret
```

3. Open the file in an editor and paste the secret as the only line. Save.
4. If your host user is not uid 1000, `chown 1000:1000 infrastructure/secrets/jenkins-agent-secret` and keep mode 600. The process in the agent image runs as uid 1000. Do not use mode 644.
5. Start the agent:

```bash
make up-agent
```

6. Refresh the node page. The goal is a connected agent. `make up-agent` only starts the container. It does not report the node as online. If the node stays offline, read the agent container logs and classify the failure before you change CasC.

## If Docker created a directory

Starting the profile once without the file makes Docker create a directory at `infrastructure/secrets/jenkins-agent-secret`. `make up-agent` refuses that and tells you to remove the accidental directory. Remove only that path, after `ls -ld` shows it is a directory you did not put secrets in.

## After a lab reset

`make reset-lab` deletes Jenkins home, which deletes the secret the controller generated. The file on the host remains and is wrong. Repeat this checkpoint. Do not reuse the old secret.

## WebSocket

The node launcher sets `webSocket: true`. The container sets `JENKINS_WEB_SOCKET=true`. Both sides must agree. A TCP agent would need port 50000, which this lab does not publish.

The agent URL is `http://jenkins:8080`, the Compose DNS name. `http://127.0.0.1:8080` inside the agent container is the agent itself, not the controller. Using the host loopback address from inside the agent is an agent failure, not a GitHub failure.
