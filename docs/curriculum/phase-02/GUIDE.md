# Phase 02: Controllers and agents

You connect the inbound agent and stop running builds on the controller.

## Learning objectives

- Explain why a controller with zero executors is the normal end state.
- Complete the operator checkpoint for the agent secret without committing it.
- Point the root pipeline at the `linux` label.
- Diagnose a wrong label and a rejected secret from the log.

## Prerequisites

Phase 01's `taskflow` job has succeeded on the built-in node. You can sign in as `admin`.

## Concepts

An **inbound agent** opens the connection to the controller. You do not open an SSH port from the controller to the agent. The agent proves itself with a secret the controller generated. WebSocket carries that connection over HTTP, so this lab does not publish port 50000.

A **label** is a string on a node. `agent { label 'linux' }` means "an executor on a node that has the label `linux`". `agent any` means any executor, including the built-in node. The built-in node is the controller. A pipeline running there can read Jenkins home. [Controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/) is the design you are moving toward.

The secret is not in `jenkins.yaml`. If it were, it would be in Git. The checkpoint exists because a secure lab cannot finish agent registration with a committed secret.

## Architecture context

CasC already created the node `linux-agent` with label `linux`, remote root `/home/jenkins/agent`, and `webSocket: true`. The container is the Compose profile `agent`. It reads `/run/secrets/jenkins-agent` from the gitignored file. Both the node and the container must use WebSocket. The URL inside the container is `http://jenkins:8080`.

## Practical exercises

1. Read `docs/operations/agent-checkpoint.md` and `infrastructure/secrets/README.md`.
2. On a paper note or in your evidence file, predict what the existing `taskflow` job does if you set the controller's `numExecutors` to `0` before the agent is online.
3. In `infrastructure/jenkins/casc/jenkins.yaml`, set the controller `numExecutors` to `0`. Restart with `make down` and `make up`. Look at the `taskflow` queue. Compare it with your prediction. This is an agent failure: the job is fine and has nowhere to run.
4. Copy the secret using the checkpoint. Run `make up-agent`. Refresh the node until it is online. Do not claim success from the shell script alone.
5. Change the root `Jenkinsfile` `agent any` to `agent { label 'linux' }`. Commit that on a branch if you like. Build `taskflow`.
6. Debugging exercise: temporarily set the label to `linux-typo`, build, and copy the queue reason. Restore `linux`. Confirm the next build runs.

Leave the controller at `0` executors once the agent is online.

## Commands

```bash
make up-agent
make status
docker compose -f infrastructure/docker-compose.yml --project-name jenkins-mastery-lab --profile agent logs --tail 100 jenkins-agent
```

`make status` shows containers. The node page shows whether Jenkins accepted the connection. Use both.

## Expected outputs

After the executor change and before the agent is online, a new build stays queued. The queue reason says there is no executor, or no node with the label, depending on whether you already changed the Jenkinsfile.

When the agent is connected, the node page shows it idle or busy, not offline. A build of `taskflow` with label `linux` runs, and the log's agent or node line names `linux-agent` rather than the built-in node.

A typo label stays queued with a reason that names `linux-typo`. pytest does not start. Restoring the label lets the same commit build.

## Troubleshooting

Secret rejected: you pasted whitespace, an old secret from a previous volume, or the file is a directory. Read the agent log. Do not turn on logging that prints the secret back to you.

Permission denied reading the secret file: uid mismatch. See the secrets README. Do not chmod 644.

WebSocket closed immediately: the node in CasC and the container disagree about `webSocket`. Compare `jenkins.yaml` with the Compose environment `JENKINS_WEB_SOCKET`.

`make up-agent` fails before Docker runs: the script rejected the secret file. That is the script protecting you. Read the message.

## Common mistakes

- Putting the secret in `.env` and committing `.env`.
- Setting executors to 0 and also stopping the agent, then "fixing" a red queue by setting executors back to 2 and never returning.
- Using `agent { label 'built-in' }` and thinking that is an agent.
- Changing only the container name and not the Jenkins node name. They must both be `linux-agent`.

## Security considerations

The secret is a credential. `git status` must not show `infrastructure/secrets/jenkins-agent-secret`.

Builds now run as the `jenkins` user in the agent container. They still run whatever the Jenkinsfile says. The gain is that they do not run as the controller process. The agent image still has no Docker socket.

Do not add the host socket so the agent can "build images early". That is Phase 10, and it is not the host socket even then.

## Knowledge-check questions

See `docs/curriculum/SOLUTIONS.md` after you answer.

1. Why does a production-style controller set `numExecutors` to 0?
2. Why is the agent secret missing from Git and from `jenkins.yaml`?
3. A build says it is waiting and the label is `linux-typo`. Which failure class is that?

## Hands-on challenge

Explain, in a short paragraph in your evidence note, what would happen if two agents used the same secret and the same node name. Use the node page and the agent log if you want to try it with a second container you remove afterwards. Do not leave a second agent running. The Remoting documentation warns against reusing a secret carelessly. Write what you observed, not what you wish happened.

## Verification criteria

- Controller `numExecutors` is `0` in `jenkins.yaml`.
- `linux-agent` is online.
- A `taskflow` build ran on that node after the Jenkinsfile label change.
- The typo-label build did not run pytest, and you restored the label.
- The secret file is untracked.

## Completion checklist

- [ ] Prediction about zero executors written down before the restart
- [ ] Secret file created with mode 600
- [ ] Agent online
- [ ] Root Jenkinsfile uses label `linux`
- [ ] Typo label reproduced and reverted
- [ ] `CURRENT_PHASE` set to `03`

## Suggested Git commit message

```text
Run the TaskFlow pipeline on the linux agent.

Move executors off the controller after the inbound agent is the only build node.
```

Do not commit the secret file. If `git status` shows it, stop and fix `.gitignore` usage. The scaffold's `.gitignore` already lists it. A force-add would be a mistake.

## Next-phase prerequisites

Phase 03 edits the same Jenkinsfile. The agent must be online, or every build will queue and you will misread syntax exercises as agent failures.
