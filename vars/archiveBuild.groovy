// Archives one explicit file under reports/ and fingerprints it.
// Globs are rejected. Call archiveArtifacts directly when you mean a glob.
// This is a guard against accidents, not a security boundary: a pipeline author
// can still call archiveArtifacts themselves.

def call(String pattern) {
    if (!(pattern ==~ /reports\/[A-Za-z0-9._-]+/)) {
        error 'archiveBuild: pattern must be a single file name under reports/'
    }
    archiveArtifacts artifacts: pattern, allowEmptyArchive: false, fingerprint: true
}
