# Local Jenkins controller for the mastery lab.
#
# Pin: Jenkins 2.580.3 LTS on Eclipse Temurin 21.
# See docs/architecture/version-selection.md.
#
# This image adds Python so the Phase 01 pipeline can run on the built-in node.
# That is a learning compromise. Phase 02 moves builds to the linux agent and
# sets the controller executor count to 0. Do not mount the host Docker socket
# into this container. The image does not install a Docker client.

FROM jenkins/jenkins:2.580.3-lts-jdk21

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-venv \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*
USER jenkins

COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

COPY casc/jenkins.yaml /var/jenkins_casc/jenkins.yaml
COPY init.groovy.d/ /usr/share/jenkins/ref/init.groovy.d/

ENV CASC_JENKINS_CONFIG=/var/jenkins_casc/jenkins.yaml \
    JAVA_OPTS="-Djenkins.install.runSetupWizard=false -Xms512m -Xmx1536m"

EXPOSE 8080
