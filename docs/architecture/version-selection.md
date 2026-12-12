# Version selection

Pins below were chosen on 2026-12-12 for a 64-bit Ubuntu workstation. Re-check them if you are reading this months later. Floating tags such as `lts` and `latest` were avoided for Jenkins itself.

## Jenkins controller

Image: `jenkins/jenkins:2.580.3-lts-jdk21`.

Jenkins documents `2.580.3` LTS on JDK 21 in the [Docker install guide](https://www.jenkins.io/doc/book/installing/docker/). The same line includes the controller image rebuild for CVE-2026-114938 (Java4Shell) on amd64. Weekly line `2.594` existed at the same time and was not used. LTS is the baseline so plugin and curriculum notes stay still while you learn.

Java: Eclipse Temurin 21, which is the JDK in that official image. The lab does not install a second JDK on the host.

If `2.580.3-lts-jdk21` is not found, try `2.580.3-jdk21` and record which tag you pulled. Do not silently switch to `latest`.

## Inbound agent

Image: `jenkins/inbound-agent:3398.v6017b_7079644-1-jdk21`.

That tag was the current JDK 21 inbound-agent tag on Docker Hub on 2026-12-12, newer than the `3396` tag called out in the Java4Shell image tracker. Remoting version numbers are not Jenkins core version numbers. A `2.580.3` controller talks to a current remoting agent as long as the remoting protocol matches. If the agent log says the protocol or the remoting version was rejected, open Manage Jenkins, then About, and compare the controller's remoting version with the agent tag before you change either side.

The agent uses WebSocket (`JENKINS_WEB_SOCKET=true`), so it does not need a separate inbound TCP port. Jenkins documents this transport in [using agents](https://www.jenkins.io/doc/book/using/using-agents/).

## Plugins

`infrastructure/jenkins/plugins.txt` lists plugin ids without versions. `jenkins-plugin-cli` resolves them against the update center while the image builds. That means two builds on different days can install different plugin versions. After the first successful image build, freeze the versions with the procedure in [plugin versions](../operations/plugin-versions.md).

The lab does not install the GitHub Checks plugin. Commit status notifications, when you configure them, come from the GitHub Branch Source plugin. Do not assume a Checks API annotation exists.

## TaskFlow

| Package | Pin | Why |
| --- | --- | --- |
| Python image | `python:3.12-slim-bookworm` | Matches a current Debian stable base. The patch tag still floats. Pinning the digest is a Phase 10 exercise. |
| FastAPI | 0.168.0 | Current on 2026-12-12. Requires Python 3.11+. |
| Uvicorn | 0.56.0 | Current on 2026-12-12. |
| pytest | 9.2.0 | Current on 2026-12-12. |
| httpx | 0.29.0 | Test client transport. |
| Ruff | 0.17.7 | Linter. Configured in `pyproject.toml`. |

## Lab Docker daemon

Opt-in image: `docker:29.10.2-dind`. That was the current Docker Official Image dind patch on 2026-12-12. It is privileged and is not started by `make up`. Rootless dind exists as `docker:29.10.2-dind-rootless` and is discussed as an alternative, not the path the curriculum depends on, because nested rootless mode fails on many desktop kernels.

## What validate does not prove

`make validate` does not pull these images and does not ask Jenkins to parse a Jenkinsfile. A green validate means the repository files and Compose model passed the local checks that were available.
