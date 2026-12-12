// Runs one allowlisted pytest suite and publishes JUnit XML.
// The suite name selects a path from this map. It is not concatenated into the shell from raw input.

def call(String suite) {
    def paths = [
        unit: 'tests/test_app.py',
        integration: 'tests/test_integration.py',
        all: 'tests',
    ]
    if (!paths.containsKey(suite)) {
        error 'runTests: suite must be unit, integration, or all'
    }
    def report = "reports/${suite}.xml"
    sh """
        . .venv/bin/activate
        mkdir -p reports
        pytest ${paths[suite]} --junitxml=${report}
    """
    junit testResults: report, allowEmptyResults: false
}
