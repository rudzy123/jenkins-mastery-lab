# Reset the lab

`make down` removes containers for this Compose project and keeps volumes. Use it when you are done for the day.

`make reset-lab` is the destructive path, and only for lab state:

```bash
CONFIRM_RESET_LAB=delete-jenkins-home make reset-lab
```

The script:

1. Refuses to run without that exact confirmation value.
2. Stops this project's controller, agent, staging, and image-build containers.
3. Deletes Docker volumes `jenkins-mastery-lab_jenkins_home` and `jenkins-mastery-lab_dind_data` if they exist.
4. Does not run `docker volume prune`, `docker system prune`, or `docker rm` against other projects.
5. Does not delete `.env` or the secret files on disk.

After a reset the agent secrets in those files are stale. Go through the [agent checkpoint](agent-checkpoint.md) again before `make up-agent`.

Your Git checkout is untouched. Jobs you created in the UI are gone, because they lived in Jenkins home. The Jenkinsfiles in Git remain.

Do not reset to recover one failed build. Wipe the workspace for that job, or fix the failure class, first.
