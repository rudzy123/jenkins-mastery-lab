# Common symptoms

## `make up` exits 2

The container may still be starting, or CasC may have aborted startup. Run `make logs`. Search for `Configuration as Code`, `Refusing to finish startup`, and `OOMKilled`.

If the security check refused startup, the controller did not come up unsecured. Restore `infrastructure/jenkins/casc/jenkins.yaml` and start again.

If the container status is `Exited (137)`, the 2g memory limit killed it. Raise `mem_limit` on the controller service only, and keep the heap (`-Xmx1536m`) below that limit.

## Login page returns nothing, `make status` shows the container healthy

You are probing a different interface than the container healthcheck. The healthcheck runs inside the container. Your browser uses `127.0.0.1` on the host. Confirm the port mapping is `127.0.0.1:8080->8080` and that no host firewall is blocking local connections. Do not add a `0.0.0.0` mapping to test this.

## `dubious ownership` when the job fetches `file:///lab`

The controller sets `safe.directory=/lab`. If you still see the error, the Git inside the image is too old to honor `GIT_CONFIG_*`, or the job is running on an agent that lost those environment variables. Compare the job's node with the Compose service environment. Do not set `safe.directory=*`.

## `mismatched algorithms: client sha1; server sha256`

The host checkout is SHA-256. Confirm with `git rev-parse --show-object-format`.

Jenkins loads `Jenkinsfile` through JGit before any stage runs. JGit still rejects 64-character object ids ([JENKINS-73504](https://issues.jenkins.io/browse/JENKINS-73504)). `hudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT` only permits the `file:///lab` URL. `GIT_DEFAULT_HASH=sha256` makes the command-line fetch match, and JGit then fails while reading the ref. This is a configuration failure. The application tests have not started.

`make up` rebuilds `.lab-sha1.git` from the local branches and tags, then mounts that directory over `/lab/.git` in the controller. The host repository and its GitHub remote stay SHA-256. Commit ids in the Jenkins log are SHA-1 ids of the same trees, so they do not match `git log` or GitHub. A later job that fetches the SHA-256 GitHub remote hits the same JGit limit.

The mirror is gitignored. `make up` sets `core.hooksPath` to `scripts/githooks` so later commits refresh it. Do not delete the Jenkins home volume to clear a bad fetch. If a failed attempt left `/var/jenkins_home/caches/git-*`, delete those cache directories and build again.

## Checkout aborted because the remote is a local directory

The git plugin refuses `file:///lab` unless the controller starts with `-Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true`. The lab Compose file sets that flag. It does not turn security off, enable signup, or publish Jenkins beyond `127.0.0.1`. Do not set the flag to fetch an arbitrary path on a shared controller.

## Permission denied on `/lab`

The mount is read-only, which is correct. A read error means the host directory is not readable by uid 1000. Directories need to be traversable (`755` is typical) and files readable (`644`). Do not chmod your entire home directory.

## Agent connects and immediately disconnects

The node name in the agent environment is `linux-agent`. The CasC name must match exactly. A second Jenkins on the machine, or an old secret from before `make reset-lab`, produces a secret mismatch. Read the secret again from the node page. Do not commit it.

## Build is green and tests did not run

Look for a skipped stage. `when` conditions skip without failing the build. Also look for `allowEmptyResults: true` in an example Jenkinsfile. The root `Jenkinsfile` sets `allowEmptyResults: false` so a missing `reports/unit.xml` fails the post section. If you copied an example over the root file, you may have dropped that.

## Plugin install fails during `make up`

The image build needs outbound HTTPS to the Jenkins update center. A corporate TLS intercept can break it. The log names the plugin id. That is an infrastructure failure. Do not delete the plugin from the list to get a green build unless you also remove the curriculum steps that need it, and record that gap.

## Workspace still contains `.venv` from a previous run

`cleanWs` is in `post { cleanup }`. A hard kill of the controller can skip it. The next checkout overlaps leftover files. Delete the workspace from the job's Workspace page, or run Wipe Out Workspace if that link is offered. Do not delete the Jenkins home volume to remove one workspace.
