// Runs ruff from the workspace virtualenv created by the pipeline.
// Call this after dependencies are installed. It does not install them.

def call() {
    sh '. .venv/bin/activate && ruff check app tests'
}
