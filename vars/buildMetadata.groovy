// Writes reports/build-metadata.txt from a library resource and archives it.
// libraryResource only resolves when this step runs as part of the shared library.
// Tokens use @NAME@ so Groovy does not treat them as string interpolation.

def call() {
    def template = libraryResource('org/taskflow/jenkins/metadata.template.txt')
    def text = template
        .replace('@JOB_NAME@', env.JOB_NAME ?: 'unknown')
        .replace('@BUILD_NUMBER@', env.BUILD_NUMBER ?: 'unknown')
        .replace('@BUILD_URL@', env.BUILD_URL ?: 'unknown')
        .replace('@GIT_COMMIT@', env.GIT_COMMIT ?: 'unknown')
    writeFile file: 'reports/build-metadata.txt', text: text
    archiveArtifacts artifacts: 'reports/build-metadata.txt', allowEmptyArchive: false, fingerprint: true
}
