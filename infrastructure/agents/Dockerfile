# Inbound agent for lab pipelines.
#
# Remoting tag observed on Docker Hub for jenkins/inbound-agent JDK 21
# on 2026-12-12. Remoting versions are not the same number as Jenkins core.
# The controller is Jenkins 2.580.3 LTS. If the agent refuses to connect,
# compare the controller's remoting version under Manage Jenkins > About
# with this tag. See docs/architecture/version-selection.md.
#
# This image has Python and Git. It does not have a Docker client and it
# does not receive the host Docker socket.

FROM jenkins/inbound-agent:3398.v6017b_7079644-1-jdk21

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-venv \
        ca-certificates \
        git \
    && rm -rf /var/lib/apt/lists/*
USER jenkins
