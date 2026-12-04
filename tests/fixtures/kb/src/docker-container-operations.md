# Docker Container Operations

Applications on the Linux application hosts run as Docker Compose projects in /opt/<app>/.

## Checking container status

- List containers, including stopped ones: `docker ps -a`.
- Read the last log lines: `docker logs --tail 100 <container>`.
- Health status of a container with a health check: `docker inspect --format '{{.State.Health.Status}}' <container>`.

## Restarting a container

1. Change to the project folder: `cd /opt/<app>`.
2. Restart one service: `docker compose restart <service>`.
3. After changing docker-compose.yml or the .env file, apply the change with `docker compose up -d` instead; a plain restart does not pick up configuration changes.
4. All services use the restart policy unless-stopped, so they come back after a host reboot.

## A container keeps restarting

1. Read its exit code: `docker inspect --format '{{.State.ExitCode}}' <container>`.
2. Exit code 137 means it was killed for running out of memory. Raise its memory limit in docker-compose.yml together with the application owner.
3. Exit code 1 means the application itself failed; read `docker logs` for the error.

## Updating an application image

1. Note the current image tag so you can roll back.
2. Pull the new image: `docker compose pull`.
3. Recreate the containers: `docker compose up -d`.
4. To roll back, set the previous tag in docker-compose.yml and run `docker compose up -d` again.
