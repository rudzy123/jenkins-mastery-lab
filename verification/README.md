# Verification

`make validate` runs the checks in `checks/`. It does not start Jenkins and it does not ask Jenkins to compile a Jenkinsfile.

| Check | Proves |
| --- | --- |
| `check_structure.py` | Expected files exist, shared-library entry points exist, Jenkinsfile braces balance |
| `check_security.py` | Localhost bind, no anonymous admin, agent profile, no host Docker socket, reset confirmation |
| `check_secrets.py` | No private-key blocks or live token prefixes in the tree |
| `check_docs.py` | Phase guides have the required sections and point at the curriculum index |
| `docker compose config` | The Compose files parse, when Docker is installed |

Brace balance is not Pipeline validation. The validate script prints that skip on purpose.

`make test` and `make lint` cover TaskFlow. They do not cover Groovy.

Evidence notes you write go in `evidence/` and are gitignored except this folder's README, `TEMPLATE.md`, and `.gitkeep`.
