// Diagnosis sample for Phase 11.
// The id below is fictional. There is no secret in this file.
// Not selected by any job. Do not invent a real token to satisfy it.

pipeline {
    agent { label 'linux' }
    stages {
        stage('Missing credential') {
            steps {
                withCredentials([string(credentialsId: 'deploy-token-does-not-exist', variable: 'TASKFLOW_TOKEN')]) {
                    sh 'echo credential step reached'
                }
            }
        }
    }
}
