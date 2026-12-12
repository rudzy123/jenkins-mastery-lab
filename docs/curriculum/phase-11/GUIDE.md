# Phase 11: Advanced operations and capstone

You do the whole lab path on one change, then diagnose a broken pipeline and explain the system.

## Learning objectives

- Run a change through branch, pull request, Jenkins, image, staging, and rollback.
- Classify at least one deliberately broken pipeline without being told the class in advance.
- Show a non-admin user being denied an admin action.
- Explain the architecture, including the parts that are still not production-ready.

## Prerequisites

Phases 00 through 10 complete. Private GitHub repository, `linux` agent online, developer user from Phase 07, and the image-build notes from Phase 10. Read `docs/curriculum/phase-11/RUBRIC.md` and `docs/curriculum/phase-11/broken/README.md`.

## Concepts

This phase has no new Jenkins primitive. The skill is choosing the failure class and the smallest fix, then saying what evidence would convince another engineer.

Operational readiness includes retention, who can build, where secrets live, and how you restart. It also includes stopping the privileged daemon when the exercise is over.

## Architecture context

Use the running lab as it is. Do not add a second controller. The capstone's deploy stays on localhost staging. The root `Jenkinsfile` remains the pull-request path and does not deploy. The deployment Jenkinsfile, or a job you restrict to `main`, performs the image and the smoke test.

A diagram you draw by hand is part of the deliverable. Include the controller, the two agents, staging, DinD, GitHub, and which arrows are outbound only.

## Practical exercises

The capstone, in order:

1. Create a feature branch.
2. Change TaskFlow in a small, testable way. A `notes` field with validation, or a `GET /tasks?done=true` filter, is enough. Add or update tests.
3. Open a pull request to your private repository.
4. Let Jenkins validate it by a scan or a push you already trigger manually. Do not create a tunnel.
5. Show parallel quality gates. The parallel example or an equivalent stage in your branch is fine. Lint and tests both run.
6. Publish JUnit results on the build.
7. Build a container image from the validated revision, on the image-build agent, not from a pull-request Jenkinsfile that the PR itself rewrote.
8. Archive build metadata and find the fingerprint.
9. Merge the pull request after the check you required is green, or write down why the check never appeared.
10. Trigger the protected deploy path. A human `input` on `main` counts.
11. Run the staging smoke test.
12. Demonstrate rollback to the previous tag and smoke-test again.
13. Diagnose one file in `docs/curriculum/phase-11/broken/`. Do not look at `SOLUTIONS.md` first. Fix a copy in a throwaway job, not the root pipeline, unless the file is a patch you mean to keep.
14. As `developer`, show one allowed build and one denied Manage Jenkins action.
15. Explain the architecture in a page or less in your evidence note. Include one thing you would not do in a real team, and why the lab does it (built-in Python was Phase 01, privileged DinD, single admin password in `.env`, library in the app repo).

Score yourself with the rubric. Be harsh. The score is for your notes, not a grade stored by this repo.

## Commands

```bash
make test
make lint
make validate
git checkout -b capstone-notes
git push -u origin HEAD
```

Deploy and DinD commands are the ones in Phase 10. Scan with Scan Repository Now.

Broken-file exercise: create a throwaway job whose script is the file you picked, or compare the file to a known-good Jenkinsfile in the editor if the file is not valid Groovy and Jenkins will not save it. `pipeline-syntax.groovy` is intentionally invalid. Your diagnosis can be the parser message you get when you paste it, or a written diff against the root `Jenkinsfile` if the UI refuses the paste. Either way, name the class before you repair it.

## Expected outputs

`make test` passes with your new behavior included.

The pull request shows a Jenkins build number. The merge commit's build, or the main branch build, is the one allowed to deploy.

Smoke test JSON contains `"status": "ok"`.

Rollback smoke test also contains `"status": "ok"`, and your notes say which tag was live before and after.

`make validate` still reports that Jenkins did not parse Jenkinsfiles. Your capstone build is the thing that parsed the real Jenkinsfile. Quote the build number.

## Troubleshooting

Use the failure-class document. During the capstone, do not ask for the class before you have copied the first error line into the evidence note.

If GitHub status never arrives, deploy only after you have a local main build you can point to, and record the missing status as a GitHub integration gap. Do not skip the smoke test to compensate.

## Common mistakes

- Deploying from the pull request build.
- Merging with a red test because the image build was green.
- Leaving DinD running.
- Fixing the broken sample by deleting the exercise file from the repo.
- Scoring yourself complete without a build number.

## Security considerations

The developer user stays non-admin. The image-build node stays off the pull-request path. No new public listener. No secret in the evidence note you might later commit.

If the capstone change adds an endpoint, keep it on the in-memory store. Do not add a database password "to make it realistic".

## Knowledge-check questions

`docs/curriculum/SOLUTIONS.md`.

1. A log says `Could not find credentials entry with ID 'deploy-token'`. Which failure class is that?
2. What evidence shows a rollback actually changed the running image?
3. Why is a public tunnel not an acceptable way to finish the GitHub part of the capstone?

## Hands-on challenge

Take the rubric category where you scored yourself lowest and do one more build that raises it. Write what changed in the evidence. If the lowest category is Jenkins knowledge, teach the CPS pause to a paragraph a new teammate could read, using your own build log as the example.

## Verification criteria

The rubric's "complete" column is the verification. At minimum the evidence note has:

- pull request URL or number
- validating build number and result
- image tag
- smoke-test output
- rollback tags
- broken-file class and the first error line
- a sentence on the developer user's denial

## Completion checklist

- [ ] All 15 capstone steps attempted
- [ ] Rubric filled in
- [ ] DinD stopped
- [ ] Root pipeline green on the default branch
- [ ] Evidence note stored locally and free of secrets
- [ ] `CURRENT_PHASE` left at `11`

## Suggested Git commit message

```text
Add a small TaskFlow change validated by Jenkins.

Keep deploy on the protected path and record rollback tags outside the pull request build.
```

Change the message if your application change is different. The message should say what the user-visible change is.

## Next-phase prerequisites

There is no Phase 12. If you continue, freeze plugin versions, separate the shared library into its own private repository, and replace privileged DinD with a daemon you can justify. Those are operations work, not a hidden chapter of this scaffold.
