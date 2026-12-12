// Sandbox-safe notification step. It prints a status line.
// It does not send mail. The lab does not configure an SMTP server or a chat plugin.
// Allowed status values are fixed so a pipeline cannot turn this into a shell command.

def call(String status) {
    def allowed = ['STARTED', 'SUCCESS', 'UNSTABLE', 'FAILURE']
    if (!allowed.contains(status)) {
        error 'notify: status must be STARTED, SUCCESS, UNSTABLE, or FAILURE'
    }
    echo "TaskFlow ${status}: job=${env.JOB_NAME} build=${env.BUILD_NUMBER} url=${env.BUILD_URL}"
}
