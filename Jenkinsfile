// Root pipeline for TaskFlow.
//
// Required plugins: workflow-aggregator, pipeline-model-definition, git,
// timestamper, ws-cleanup, junit.
//
// `agent any` is intentional for Phase 01. The built-in node has two executors
// and Python. Phase 02 moves this pipeline to `agent { label 'linux' }` and
// sets the controller executor count to 0.
//
// This pipeline does not deploy and does not build a container image.
// Deployment stays in pipelines/deployment/Jenkinsfile until you choose to use it.

pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '20'))
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    python -m pip install --upgrade pip
                    python -m pip install -r app/requirements.txt -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '. .venv/bin/activate && ruff check app tests'
            }
        }

        stage('Unit test') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    pytest tests/test_app.py --junitxml=reports/unit.xml
                '''
            }
        }

        stage('Build verification') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python -c "from app.main import app; assert app.title == 'TaskFlow'"
                '''
            }
        }
    }

    post {
        always {
            // pytest writes reports/unit.xml even when assertions fail, so a
            // test failure is still published. If this step says the file is
            // missing, pytest never started. Read upward in the log.
            junit allowEmptyResults: false, testResults: 'reports/unit.xml'
            archiveArtifacts artifacts: 'reports/unit.xml', allowEmptyArchive: true, fingerprint: true
        }
        cleanup {
            cleanWs(deleteDirs: true, disableDeferredWipeout: true)
        }
    }
}
