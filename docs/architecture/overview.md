# Architecture

TaskFlow is the application under test. Jenkins is the system under study.

## Controller

The controller container is built from `jenkins/jenkins:2.580.3-lts-jdk21`. Configuration as Code sets:

- a local user named `admin`, with signup disabled
- matrix authorization that grants Administer only to `admin`
- two executors on the built-in node, labeled `built-in`, so Phase 01 has somewhere to run
- a permanent inbound node named `linux-agent`, labeled `linux`, using WebSocket

The built-in executors are a teaching compromise. Jenkins' own guidance is to run builds on agents and leave the controller for scheduling and the UI. Phase 02 makes that change. See [controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/).

HTTP is published as `127.0.0.1:8080` only. Port 50000 is not published. The agent connects to `http://jenkins:8080` on the Compose network named `jenkins-mastery-lab`.

The repository is mounted read-only at `/lab`. Git is told that `/lab` is a safe directory so a UID mismatch does not abort `file:///lab` with "dubious ownership". That setting does not make the mount writable.

`.lab-sha1.git` is mounted over `/lab/.git`. The controller loads the Jenkinsfile with JGit, which cannot read SHA-256 object ids. `make up` rebuilds that mirror from the local branches. The host repository's object format is left as it is.

The controller image includes Python 3 so the Phase 01 pipeline can create a virtualenv. It does not include a Docker client. The host Docker socket is not mounted.

## Agent

`linux-agent` is defined in CasC so the controller can mint an inbound secret on first boot. The secret is stored in the Jenkins home volume. You copy it to `infrastructure/secrets/jenkins-agent-secret` in Phase 02. The agent container is a Compose profile and is not started by `make up`.

The agent image is `jenkins/inbound-agent:3398.v6017b_7079644-1-jdk21` plus Python and Git. Remoting's `-secret @file` form keeps the secret off the `JENKINS_SECRET` environment variable. The upstream entrypoint would otherwise put that variable on the Java command line.

## Staging and image build

`taskflow-staging` uses `app/Dockerfile` and is a Compose profile. It listens on `127.0.0.1:8000`.

Image builds use a second Compose file. A privileged Docker-in-Docker container sits on a network the controller does not join. A separate agent labeled `image-build` has the Docker CLI and `DOCKER_HOST=tcp://dind:2375`. Tradeoffs: [lab boundaries](../security/lab-boundaries.md).

## What is intentionally absent

- No job is created for you. Creating the first job is Phase 01.
- No GitHub credential, webhook, or tunnel.
- The shared library is not configured in Jenkins until Phase 09, and the guide tells you to scope it to a folder so it stays sandboxed.
- Plugin versions are resolved when the controller image is built. They are not locked until you freeze them.

## Persistence

| Store | Survives `make down` | Deleted by reset |
| --- | --- | --- |
| Jenkins home volume | yes | yes |
| DinD volume | yes | yes |
| `.env` and secret files on the host | yes | no, but agent secrets become invalid |
| Git working tree | yes | no |
