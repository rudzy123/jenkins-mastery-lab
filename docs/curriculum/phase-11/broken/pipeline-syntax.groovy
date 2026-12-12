// INTENTIONALLY INVALID. Diagnosis sample for Phase 11.
// Not a Jenkinsfile. Not referenced by a job.
// Missing closing braces so the declarative model cannot parse.

pipeline {
    agent any
    stages {
        stage('Broken') {
            steps {
                sh 'echo this stage is not closed'
            }
    }
}
