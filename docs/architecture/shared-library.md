# Shared library

Jenkins loads a shared library from `vars/`, `src/`, and `resources/` at the root of a Git repository. This lab keeps those directories next to TaskFlow so you can read them in one place. A production library is usually a separate repository so an application pull request cannot change the library steps that will build it.

Official reference: [Extending with Shared Libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/).

## What each directory is for

| Path | Jenkins loads it as |
| --- | --- |
| `vars/notify.groovy` | A global variable `notify` whose `call` is the step body |
| `src/org/taskflow/jenkins/BuildInfo.groovy` | A class on the library classpath |
| `resources/org/taskflow/jenkins/metadata.template.txt` | A file returned by `libraryResource` |

`vars` steps in this repo only call Pipeline steps (`echo`, `sh`, `error`, `junit`, `writeFile`, `archiveArtifacts`, `libraryResource`). They do not call `Jenkins.get`, `new File`, or a shell built from a free-form argument.

## Trusted and untrusted

A **global** shared library, configured by an administrator under Manage Jenkins, is trusted. It runs outside the Groovy sandbox. A mistake or a malicious change can do anything the controller can do.

A **folder** library is not trusted by default. It runs in the sandbox. Steps such as `sh` and `echo` are allowed. Arbitrary Java is not. That is the right scope for this lab.

Configure it on a folder, not as a global trusted library:

1. Create a folder, for example `taskflow`.
2. Move or create the pipeline job inside that folder.
3. Open the folder, then Configure, then Pipeline Libraries.
4. Name: `taskflow-lab`. Default version: your default branch.
5. Retrieval: Modern SCM, Git, repository `file:///lab` for local practice or your private GitHub URL later.
6. Leave the library untrusted. Do not tick an option that disables the sandbox.
7. You may allow the default version to be overridden so a Jenkinsfile can request a tag.

Load it explicitly:

```groovy
@Library('taskflow-lab') _
notify('STARTED')
```

The underscore is required when the annotation's return value is unused. Implicit loading is convenient and also hides the dependency. Prefer the annotation until you can explain both.

## Versioning

Put the library version in a Git tag such as `lib-v1`. In the Jenkinsfile:

```groovy
@Library('taskflow-lab@lib-v1') _
```

The part after `@` is a branch, tag, or commit. It is not a Maven version. Changing a `vars` step without changing the tag changes every build that tracks the branch. Tags give you a rollback: point the annotation back at the previous tag.

## Unit testing strategy

Jenkins Pipeline Unit (`com.lesfurets:jenkins-pipeline-unit`) can execute a pipeline or a `vars` step in a JVM test and assert which steps were called. That project needs Gradle or Maven and a JDK on the host. `make test` does not run it. The repository check only proves the directories, the `call` methods, the package name, and the resource file exist.

When you add a Pipeline Unit test in Phase 09, keep it out of `make test` until it passes locally, and do not mock away the allowlists in `runTests` and `archiveBuild`. Those allowlists are the behavior worth asserting.

`buildInfoFromClass` constructs `org.taskflow.jenkins.BuildInfo`. The sandbox may reject that constructor. If it does, do not approve `java.io.File` or `jenkins.model.Jenkins get` while you are there. Use `buildMetadata`, which stays on Pipeline steps.

## Loading examples that are not active

`pipelines/deployment/Jenkinsfile` does not load the library. Add a library call only in a branch you are using for Phase 09, after the folder library exists. A Jenkinsfile that calls `notify` before the library is configured fails at the start of the run. That failure is configuration, not an application test failure.
