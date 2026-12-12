# Staging

Staging is the optional `taskflow-staging` service in `infrastructure/docker-compose.yml`. It uses `app/Dockerfile`. There is no second application Dockerfile, so the image you build and the image you deploy cannot drift apart by accident.

It is not started by `make up`. Start it with `make up-staging` when you reach Phase 10. Compose publishes it on `127.0.0.1:8000` only.

The service name on the lab network is `taskflow-staging`. A pipeline agent on that network can call `http://taskflow-staging:8000/health` without opening a host port.

Rollback in this lab means running a previous image tag, not editing the database. TaskFlow keeps tasks in memory, so a new container starts empty. That limitation is part of the lesson.
