# Recipes use ">" via .RECIPEPREFIX so a checkout that rewrites tabs still works.
.RECIPEPREFIX = >
.DEFAULT_GOAL := help

.PHONY: help test lint validate up down logs status build build-app up-agent up-staging up-image-build reset-lab

help:
> @echo "TaskFlow Jenkins mastery lab"
> @echo "  make test              Run unit and integration tests. Does not start Jenkins."
> @echo "  make lint              Run ruff. Does not start Jenkins."
> @echo "  make validate          Run repository checks. Does not start Jenkins or claim Pipeline validation."
> @echo "  make build-app         Build the TaskFlow image. Does not start it."
> @echo "  make build             Build the controller and linux agent images. Does not start them."
> @echo "  make up                Start the controller on 127.0.0.1:8080."
> @echo "  make down              Stop lab containers. Keeps Docker volumes."
> @echo "  make logs              Print recent controller logs and exit."
> @echo "  make status            Show this project's containers and probe the login page."
> @echo "  make up-agent          Start the inbound agent after the Phase 02 checkpoint."
> @echo "  make up-staging        Start TaskFlow on 127.0.0.1:8000."
> @echo "  make up-image-build    Start privileged lab DinD. Requires I_UNDERSTAND_LAB_DIND=yes."
> @echo "  make reset-lab         Delete lab volumes. Requires CONFIRM_RESET_LAB=delete-jenkins-home."

test:
> bash scripts/test.sh

lint:
> bash scripts/lint.sh

validate:
> bash scripts/validate.sh

build-app:
> docker build -t taskflow:local app

build:
> bash scripts/build-images.sh

up:
> bash scripts/up.sh

down:
> bash scripts/down.sh

logs:
> bash scripts/logs.sh

status:
> bash scripts/status.sh

up-agent:
> bash scripts/up-agent.sh

up-staging:
> bash scripts/up-staging.sh

up-image-build:
> bash scripts/up-image-build.sh

reset-lab:
> bash scripts/reset-lab.sh
