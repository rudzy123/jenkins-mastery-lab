# Artifacts and containers

Three stores show up in conversation as "the artifact". They are not interchangeable.

## Jenkins archived artifacts

`archiveArtifacts` copies files from the workspace into the build record on the controller. They stay with that build number until the retention policy deletes the build or its artifacts.

The root `Jenkinsfile` archives `reports/unit.xml` and fingerprints it. A fingerprint is a checksum Jenkins records so you can ask which builds produced the same bytes. The build page links to "See Fingerprints".

Retention in the root pipeline keeps 20 builds and 20 artifact sets:

```groovy
buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '20'))
```

`numToKeepStr` limits build records and logs. `artifactNumToKeepStr` limits archived files. They can differ. This lab keeps them equal because the archived file is a small JUnit report.

Archived artifacts are not on the agent after `cleanWs`, and they are not a container image.

## Container images

An image is a filesystem snapshot plus metadata, stored by a Docker daemon. Phase 10 builds `taskflow:build-<number>` on the lab DinD daemon and moves the `taskflow:staging` tag. The image is not inside the Jenkins build record unless you also `docker save` a tar and archive that tar. This lab does not archive image tars. They are large and they duplicate the daemon's store.

The staging container runs `taskflow:staging` from `app/Dockerfile`. There is not a second Dockerfile.

## External artifact repository

A repository such as a container registry or a file server stores bytes independently of one Jenkins build. This lab does not deploy Nexus, Artifactory, or a cloud registry. You do not need a paid service.

The local stand-in is the DinD image store plus the Jenkins fingerprint of `reports/build-metadata.txt`. The metadata file records the image tag and the build URL. That is traceability: from a build page you can see which tag was produced, and on the daemon you can see whether that tag still exists.

`docker save` and `docker load` move an image as a tar between daemons. That tar is a file. If you archived it, it would become a Jenkins artifact. The lab explains that path and does not make it the default, because a multi-hundred-megabyte archive on the controller teaches the wrong retention habit.

## Rollback

Rollback is retagging `taskflow:previous` back to `taskflow:staging` and recreating the staging container. TaskFlow keeps tasks in memory, so the new process starts with an empty list. You are rolling back the program, not the data. Say that out loud when you do the exercise. It is the limitation of this application, and it is why a real service needs a migration story the lab does not pretend to have.

## Smoke test

After staging is up, from the host:

```bash
curl -fsS http://127.0.0.1:8000/health
```

From the `linux` agent, the same service is `http://taskflow-staging:8000/health` on the Compose network. A failure to connect is infrastructure. A JSON body that is not `"status":"ok"` is an application failure.
