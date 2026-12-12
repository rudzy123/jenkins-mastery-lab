# Pipeline examples

The root `Jenkinsfile` is the pipeline Jenkins should run for the first job and, later, for multibranch scanning. The files in this directory are examples and templates. They are not selected automatically, because multibranch uses the repository root `Jenkinsfile` unless you change the job's Script Path.

| Path | What it teaches | Required plugins |
| --- | --- | --- |
| `declarative/Jenkinsfile` | Parameters, environment, `when`, timeout, retry, post conditions, build metadata | workflow-aggregator, pipeline-model-definition, git, timestamper, junit, ws-cleanup |
| `scripted/Jenkinsfile` | Scripted execution on the same CPS runtime, `node`, try/catch/finally | workflow-aggregator, git, junit, ws-cleanup |
| `parallel/Jenkinsfile` | Parallel branches with separate workspaces | workflow-aggregator, pipeline-model-definition, git, junit, ws-cleanup |
| `multibranch/Jenkinsfile` | `changeRequest()` and `branch` conditions | pipeline-model-definition, git, junit |
| `security/Jenkinsfile` | `withCredentials` without printing the secret | credentials-binding, plain-credentials, workflow-aggregator |
| `deployment/Jenkinsfile` | Gated image build, staging smoke test, rollback outline | workflow-aggregator, git, junit. Docker CLI on the `image-build` agent for the gated stage |

Do not point a job at `docs/curriculum/phase-11/broken/`. Those files are diagnosis exercises.

## Declarative and Scripted are not two file formats

Both kinds of Jenkinsfile run on the Pipeline: Groovy plugin (`workflow-cps`). That plugin transforms the program into continuation-passing style (CPS). At each step, such as `sh` or `checkout`, Jenkins can pause the program, write its state to disk, and resume later, including after a controller restart.

Declarative Pipeline (`pipeline-model-definition`) is a structured model that is checked before the run starts, then executed on that same CPS runtime. A structural mistake, such as a `stage` placed where the model does not allow it, fails in the declarative validator. Scripted Pipeline is Groovy executed directly by the CPS engine. A mistake is often an exception at the moment that line runs, so earlier stages may already have succeeded.

Scripted Pipeline's execution model has practical consequences:

- `node` allocates an executor and a workspace. The executor stays allocated until the block ends. Declarative `agent` is the structured way to express the same allocation.
- Local values that must survive a step have to be serializable. A raw file handle or a network socket held across `sh` causes a serialization failure. That is a pipeline runtime failure, not an application test failure.
- `stage` names a section of the log and the stage view. It does not by itself allocate an agent.
- Methods and closures in the Jenkinsfile are CPS-transformed. Some ordinary Groovy, including certain iterators and `synchronized`, is not CPS-safe. The failure names the construct. See [Pipeline CPS method mismatches](https://www.jenkins.io/doc/book/pipeline/cps-method-mismatches/).
- Declarative `script { }` drops into this scripted runtime for a few statements. It is an escape hatch, not a second engine.

Syntax reference: [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/).

## Agent labels in these examples

Examples that say `agent any` can use the built-in node during Phase 01. Examples that say `agent { label 'linux' }` wait until the Phase 02 agent is online. A build that stays in "Waiting for next available executor" is an agent or label problem. Read the queue reason before changing the Jenkinsfile.

## Deprecated APIs these examples avoid

- The word "slave" in labels, node names, and new scripts.
- Launching agents with `-jnlpUrl`. The lab uses WebSocket and `-secret @file`.
- The old `archive` step. Use `archiveArtifacts`.
- Assigning a raw `JUnitResultArchiver` class. Use the `junit` step.
- `docker.withRegistry` against the host daemon. Image builds, when you enable them, use the Docker CLI and `DOCKER_HOST` on the isolated agent.
- Implicit `${ENV}` interpolation inside a double-quoted `sh` when the value is a credential. Bind credentials to environment variables and let the shell read them, so the Groovy string does not capture the secret.
