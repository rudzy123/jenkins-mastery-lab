## Summary

- What changed in TaskFlow or in the pipeline
- Which Jenkins job and build number validated it

## Test plan

- [ ] `make test` and `make lint` on the host
- [ ] Jenkins build number and result recorded
- [ ] JUnit results visible on that build, if the pipeline runs tests
- [ ] No `.env`, agent secret, token, or private key in the diff
- [ ] Pull-request builds do not use the `image-build` agent

## Evidence

Build:

Failure class, if the build was red:

Do not paste credentials or agent secrets.
