// Diagnosis sample for Phase 11.
// Valid Groovy structure, useless label. Not selected by any job.

pipeline {
    agent { label 'no-such-agent' }
    stages {
        stage('Will not schedule') {
            steps {
                sh 'echo this shell does not run while the label is missing'
            }
        }
    }
}
