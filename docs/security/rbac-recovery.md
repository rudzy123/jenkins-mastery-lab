# Recovering from an authorization mistake

The baseline is matrix authorization: user `admin` has Overall/Administer, signup is off, anonymous is not listed. Phase 07 adds a less privileged user. A bad edit can remove your own Administer grant or make CasC fail.

Jenkins re-reads `infrastructure/jenkins/casc/jenkins.yaml` on startup because that file is mounted into the container. Fix the file on the host. You do not need a running UI.

## Preferred recovery

1. `make down`. This keeps the Jenkins home volume.
2. Restore the file from Git:

```bash
git checkout -- infrastructure/jenkins/casc/jenkins.yaml
```

3. Confirm the file still contains `allowsSignup: false`, does not contain `anonymous`, and grants `Overall/Administer` to `admin`.
4. `make up`.
5. Sign in as `admin`.

If startup still fails, `make logs` and find the first CasC error. A YAML indentation error is a configuration failure. Fix that line. Do not delete the security realm to make the log quieter.

## If the volume has drifted

CasC applies the mounted YAML at startup, including from `01-require-security.groovy`. A UI change that is not in the YAML is overwritten on the next start for the sections the YAML owns. Jobs you created are not in the YAML, so they remain.

If you changed authorization in the UI and the next restart restored the YAML, that is the lab working as designed. Put the experiment in the YAML so it is reviewable.

## What not to do

- Do not set `useSecurity` to false.
- Do not delete `JENKINS_HOME` as the first response. `make reset-lab` wipes jobs and the agent secret. Use it when you mean that.
- Do not publish the controller on a public interface while security is broken.
- Do not add anonymous Administer "temporarily".

The init script will refuse an unsecured controller. If you comment that script out to get in, you have removed the guard that makes the skipped setup wizard safe. Restore the script in the same session, rebuild the controller image so the ref copy is updated, and reset the home volume only if the old copy of the script is still the one Jenkins runs. The ref copy is applied when the home volume is first created. An existing volume keeps the script it already has under `init.groovy.d` inside the volume. After a bad edit to that copy, `make reset-lab` plus a rebuilt image is the clean path. Try the YAML restore first.
