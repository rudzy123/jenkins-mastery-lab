package org.taskflow.jenkins

/**
 * Plain data for a build. No pipeline steps and no file or network access.
 * Pipeline steps belong in vars/, where the CPS runtime expects them.
 * This class is Serializable so a pipeline can keep an instance across a step.
 */
class BuildInfo implements Serializable {
    private static final long serialVersionUID = 1L

    final String jobName
    final String buildNumber

    BuildInfo(String jobName, String buildNumber) {
        this.jobName = jobName
        this.buildNumber = buildNumber
    }

    String summary() {
        return "job=${jobName} build=${buildNumber}"
    }
}
