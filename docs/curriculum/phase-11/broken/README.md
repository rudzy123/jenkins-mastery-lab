# Broken samples

These files are not jobs. Nothing in Compose or in the root `Jenkinsfile` loads them. Paste one into a throwaway job, or diff it against a working file, during Phase 11.

| File | What to notice | Do not |
| --- | --- | --- |
| `pipeline-syntax.groovy` | The structure is not valid Declarative Pipeline | Do not replace the root `Jenkinsfile` with it |
| `agent-label.groovy` | The label does not exist | Do not add a node with that label to make it pass |
| `credential-failure.groovy` | The credential id is not one you created | Do not create that id with a real token just to turn it green |
| `casc-snippet.yaml` | The snippet is not valid for this lab's baseline | Do not merge it into `jenkins.yaml` |

Classify each one you touch before you repair the throwaway copy. Classes are listed in `docs/troubleshooting/failure-classes.md`.

`SOLUTIONS.md` names the intended class for each file. Use it after you have written a class down, not before.
