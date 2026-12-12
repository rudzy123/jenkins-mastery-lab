# Phase 10: Containers, artifacts, and deployment

You build a TaskFlow image on an isolated daemon, smoke-test staging, and roll the tag backward.

## Learning objectives

- Distinguish a Jenkins archived artifact, a container image, and an external repository.
- Tag an image with the build number and move a `staging` tag deliberately.
- Run a smoke test against the staging service.
- Roll back by retagging, and say what happens to in-memory tasks.

## Prerequisites

Phase 09 complete. Read `docs/operations/artifacts-and-containers.md` and `docs/security/lab-boundaries.md`. The `linux` agent is online. You understand that the next daemon is privileged.

## Concepts

`archiveArtifacts` stores a file on the build. `docker build` stores an image in a daemon. A registry would store an image outside both. This lab does not run a registry.

The image-build Compose file starts `docker:29.10.2-dind` as a privileged container on a network the controller does not join. The `image-build` agent has a Docker CLI and `DOCKER_HOST=tcp://dind:2375`. TLS is off on that network. Anyone on that network controls the daemon.

`pipelines/deployment/Jenkinsfile` is the map. It is not the root pipeline. The image stage runs only when `ALLOW_LAB_IMAGE_BUILD=true`. The smoke stage runs only when `ALLOW_LAB_DEPLOY=true`. An `input` step asks a human before a protected deploy on `main` in a multibranch job. On a plain Pipeline job, `when { branch 'main' }` does not match, so that approval stage is skipped. That skip is expected if you are not on multibranch yet.

Rollback is `docker tag taskflow:previous taskflow:staging` and recreating the container. TaskFlow's tasks were in memory. They are gone. You rolled back code, not data.

## Architecture context

Create a Jenkins node `image-build-agent` with label `image-build`, WebSocket, remote root `/home/jenkins/agent`. It is a different node from `linux-agent`, with a different secret file: `infrastructure/secrets/image-build-agent-secret`. Do not schedule pull requests on it.

Staging is `make up-staging`, published on `127.0.0.1:8000`, image `taskflow:staging` only after you point the service at the tag you built. The default Compose service **builds** `app/Dockerfile` itself via `docker compose build`. That uses the host Docker daemon, which is outside the Jenkins agent. For the Jenkins exercise, build on the lab DinD daemon, `docker save` / `docker load` onto the host if you must run `make up-staging` from that image, or retag inside DinD and run a one-off container on that daemon's network. The simplest smoke path that stays honest:

1. Build and tag inside DinD from the pipeline.
2. From a host shell that is **not** the controller, you may `docker save` from a `docker` CLI pointed at DinD only if you published nothing and you are deliberately using that daemon. The curriculum smoke test from the `linux` agent uses `http://taskflow-staging:8000` after `make up-staging`, which builds with the host engine from the same Dockerfile.

Do both once, and write which daemon built which image. They can differ if the Dockerfile changed between them. That is the traceability lesson.

## Practical exercises

1. Without starting DinD, answer: if a pull request Jenkinsfile runs `docker version` on `linux`, what happens? Confirm on a throwaway `sh 'docker version'` on the `linux` agent. Classify the failure.
2. Read every comment in `infrastructure/docker-compose.image-build.yml`.
3. Create the image-build node and secret file. Start the profile only with the acknowledgement:

```bash
I_UNDERSTAND_LAB_DIND=yes make up-image-build
```

4. Set `ALLOW_LAB_IMAGE_BUILD=true` for a job that uses `pipelines/deployment/Jenkinsfile` or a shorter Jenkinsfile you write that only builds and archives metadata. The job's agent for the build stage must be `image-build`.
5. Confirm `docker version` in that build talks to DinD. The server version should be 29.10.2 or whatever the daemon reports. Record it. If it reports your host engine's version and you did not intend that, you pointed at the host. Stop and fix `DOCKER_HOST`.
6. `make up-staging` and `curl -fsS http://127.0.0.1:8000/health`.
7. Tag rollback on the daemon you used: tag current staging as previous, build a harmless Dockerfile label change or retag an older image, smoke test, then retag previous back and smoke test again.
8. Archive `reports/build-metadata.txt` and find its fingerprint on the build.

## Commands

```bash
I_UNDERSTAND_LAB_DIND=yes make up-image-build
make up-staging
curl -fsS http://127.0.0.1:8000/health
make down
```

`make down` stops DinD and staging and keeps volumes. Use it when you are finished so the privileged daemon does not stay up overnight.

Smoke from the agent, when staging is on the lab network:

```bash
python3 - <<'PY'
import urllib.request
print(urllib.request.urlopen("http://taskflow-staging:8000/health", timeout=5).read().decode())
PY
```

## Expected outputs

`docker version` on `linux` fails because there is no Docker client. That is an agent capability gap you left in place on purpose.

`make up-image-build` without the variable exits 1 and does not start the daemon.

Health JSON contains `"status":"ok"` and `"service":"taskflow"`.

The metadata artifact contains the image tag and the build URL. The fingerprint page lists the build.

After rollback, health still returns ok, because both tags are TaskFlow. The build metadata of the running tag is how you know which one it is. If you did not record the tag, you cannot tell rollback from a no-op. That gap is part of the exercise if you forget. Do it again with the tag written down.

## Troubleshooting

DinD exits immediately: read `docker compose` logs for the `dind` service. Privileged mode blocked by a policy is an infrastructure failure. Do not mount the host socket as a workaround.

`image-build-agent` offline: secret or node name. Agent failure. The image may still build on the daemon from your laptop and teach you nothing about Jenkins. Fix the agent.

Smoke connection refused: staging is not running, or you used `127.0.0.1` inside the agent. Inside the agent, `127.0.0.1` is the agent. Use the service name on the lab network, or curl from the host to `127.0.0.1:8000`.

`when` skipped the only stage that builds: the environment variable is missing. The build is green and did nothing. Check the stage view for skipped. That is configuration.

## Common mistakes

- Mounting `/var/run/docker.sock` because DinD was slow.
- Using the image-build label in the root Jenkinsfile, so every branch build gets the privileged daemon.
- Calling a retag a rollback when you did not record the previous digest or tag.
- Expecting tasks created before rollback to still be there.

## Security considerations

The acknowledgement variable is not a control a malicious pipeline can set to become safe. It only stops you from starting the daemon casually.

Leave the profile stopped when you are not in the exercise. `make down` does that.

Untrusted pull requests stay on `linux`.

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. What do Jenkins archived artifacts, container images, and an external repository each store?
2. Why is `image-build` a different node from `linux`?
3. What does tagging `taskflow:previous` before moving `taskflow:staging` accomplish?

## Hands-on challenge

Pin `python:3.12-slim-bookworm` to a digest in `app/Dockerfile` on a branch, rebuild, and write the digest in the metadata file. Do not force-push the tag over an old image without changing the metadata. Revert the digest pin if you do not want it in the default lab, and say why a floating patch tag is a supply-chain choice.

## Verification criteria

- `docker version` fails on `linux` and succeeds on `image-build` against DinD.
- A build archives metadata with a fingerprint.
- Health check succeeds for staging.
- You performed a rollback and wrote both tags in the evidence note.
- The privileged service is stopped at the end of the session.

## Completion checklist

- [ ] Boundaries doc read before DinD
- [ ] Image built by Jenkins on the lab daemon
- [ ] Staging smoke test recorded
- [ ] Rollback recorded
- [ ] DinD stopped
- [ ] `CURRENT_PHASE` set to `11`

## Suggested Git commit message

```text
Record image tags in the TaskFlow build metadata.

Build on the lab daemon and keep the privileged profile out of the default Compose file.
```

## Next-phase prerequisites

You can deploy and roll back on the lab. Phase 11 asks you to do the whole path, including a broken pipeline, without a new lecture. Read `docs/curriculum/phase-11/RUBRIC.md` before you start the capstone.
