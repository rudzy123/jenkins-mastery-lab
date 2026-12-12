# Capstone rubric

Score each category 0, 1, or 2. Quote a build number, a log line, or a file path in the evidence column. A score without evidence is 0.

| Category | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Correctness | Tests fail or the new behavior has no test | Tests pass and the smoke test passes | Tests, pull-request build, smoke test, and rollback all pass, and you can say what the user-visible change is |
| Security | Anonymous access, a committed secret, a public listener, or a pull request that can use DinD | Admin-only lab, no committed secret, and you can describe one remaining risk | Developer user denied an admin action, credentials not on the pull-request path, DinD stopped, trust setting written down |
| Reliability | Deploy with no previous tag and no smoke test | Smoke test recorded once | Previous tag recorded before the move, smoke test after deploy and after rollback |
| Maintainability | Jenkinsfile edited only in the UI | Jenkinsfile in Git, hard to read | Stages named, library or pipeline change reviewable, no dead `allowEmptyResults` hiding the gate |
| Troubleshooting | The failure class is a guess | The class matches the first error, the fix is broad | The class, the first error line, and the smallest fix are written down, and a second failure was not introduced to hide the first |
| Jenkins knowledge | Cannot say where the build ran | Can name the agent, the stage, and the plugin that published tests | Can explain CPS versus declarative validation, and why the controller executors are 0 |
| Operational readiness | Controller left with executors and DinD still running, no retention story | `make down` used, retention settings located in the Jenkinsfile | You can restart the lab from `make up`, recover CasC from Git, and say what `make reset-lab` destroys |

Maximum is 14. A useful personal bar is 10 or higher, with no category at 0.

This file does not record your score. Keep the numbers in `verification/evidence/`, which is gitignored for local notes.
