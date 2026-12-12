// Experiment for Phase 09. Not used by the root pipeline.
//
// An untrusted folder library runs in the Groovy sandbox. Jenkins may reject
// `new org.taskflow.jenkins.BuildInfo`. If it does, leave the signature
// unapproved and use the buildMetadata step instead.
// Do not approve script signatures for Jenkins.get, Hudson.instance, or java.io.File
// while investigating this rejection.

def call() {
    def info = new org.taskflow.jenkins.BuildInfo(
        env.JOB_NAME ?: 'unknown',
        env.BUILD_NUMBER ?: 'unknown'
    )
    echo info.summary()
}
