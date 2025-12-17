# Exercise

We want to provide a Python-frontend/backend app based on a Redis DB inside Docker.

## Step 1 - Redis
- identify the official Redis Docker image on [Docker Hub](https://hub.docker.com)
- to experiment, start a Docker container based on this image (tag "latest") in the background and provide a parameter which sets a name for the container
- verify that indeed the desired container is up
- show the logfiles generated during the startup of the container
- open an interactive shell session to this container
- connect to the database instance using the command `redis-cli`
- use the command `PING` to test if the DB is working (expected outcome: `PONG`)
- optional further commands to try
  - `SET mykey "hello"`
  - `GET mykey`
  - `KEYS *`
- exit the Redis shell using `exit`
- exit the container shell using `exit`
- stop and remove the Redis container

## Step 2 - Redis Accessible via Network
- start another Redis container as before, but now expose the port to which Redis is listening to your Docker host
  - Hint: identify the port number via the documentation on Docker hub - or via analyzing the image
- verify via `docker ps` that the port is exposed
- optional: test it locally
  - if you have `netcat` installed: `echo -e "PING\r" | nc localhost <redis-port>`
  - you can also replace `nc` with `ncat`, which can be downloaded via https://nmap.org/download.html
- optional: use the following command together with the name of the Redis container to identify its IP address
  - `docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' <redis-container-name>`
- optional: access the Redis DB from a separate Docker container
  - `docker run --rm -it toolbelt/netcat <redis-container-ip> <redis-port>`
  - `PING`
  - `QUIT`
- stop both containers

## Step 3 - Compose Setup for Redis
- consider the following skeleton `compose.yml` file
```yaml
services:
  <some-service-name>:
    image: <image-name>
    ports:
      - <host-port>:<container-port>
    volumes:
      - <local-directory>:/data
```
- create your own version to start a redis container
- startup the Redis container setup
  - `docker compose up -d`
- verify that indeed, the Redis DB is accessible
- terminate the docker compose setup
  - `docker compose down`

## Step 4 - Python Backend App Container
- identify the official Python Docker image on [Docker Hub](https://hub.docker.com) and identify a small but current version
- to experiment, start a Docker container with an interactive shell based on this image and provide a parameter which sets a name for the container
- execute the Python interpreter using `python` and identify the version
- terminate the Python interpreter using Ctrl-D
- exit the container shell using `exit`
- stop and remove the Python container

## Step 5 - Python Backend Continued
- start a new interactive Docker container based on the Python image (don't forget to add the command `bash` after the image name), where you mount the local directory containing the provided code to some directory inside the container
- cd to the directory to which you mounted the directory using the `cd` command
- make sure that you find indeed all files expected (command: `ls`)
- verify that you can install all the projects dependencies
  - `pip install -r requirements.txt`
- try to start the application
  - `uvicorn main:app --host 0.0.0.0 --port 8000`
- terminate the Python interpreter using Ctrl-C
- exit the container shell using `exit`
- stop and remove the container

## Step 6 - Backend Container Image
- create a `Dockerfile` for your Python application, based on the Python image version identified above
- use the `WORKDIR` command to set some particular directory in which you plan to work
- now use the appropriate commands to
  1. copy the `requirements.txt` file to your local dir (workdir)
  2. install the dependencies
     - `pip install -r requirements.txt`
  3. also copy `main.py` to your local dir
- finally, use `CMD` to set the command to execute (`uvicorn ...`)
- make sure that you can successfully build a Docker image based on this `Dockerfile`
- verify that there is a new Docker image for your build
- verify that the image contains the relevant files, i.e.
  - temporarily create a backend Docker container from the image (`-d`)
  - inspect the log file of the container
  - when done, exit and get rid of the container
- remove the docker image generated

## Step 7 - Add Backend to docker-compose
- consider the following extra skeleton section for your `compose.yml` file
```yaml
  <name-of-backend-service>:
    build: <directory-with-Dockerfile> # might be .
    ports:
      - <host-port>:<container-port>
    depends_on:
      - <name-of-redis-service>
    environment:
      - REDIS_HOST=<name-of-redis-service> # where to access DB
```
- add a respective service to your `compose.yml` file for your backend service
  - make sure to use the correct values according to your backend application
- start the docker compose setup consisting of two containers using the appropriate command
  - `docker compose up -d --build`
- open your browser and access the backend app using localhost and the respective port used in the compose setup
- verify that you can interact with the app - and the container
- optionally, also directly access the Redis database to find your values added to the database
- stop and remove the docker-compose setup

## Step 8 - Optional: Add Frontend Service
- in the directory `frontend` you can find another Python app providing a nicer frontend that is using a backend API
- similarly to above, create a `Dockerfile` for your Python frontend app
- make sure that the docker image can be built properly from the Dockerfile
- consider the following extra skeleton section for your `compose.yml` file
```yaml
  <name-of-frontend-service>:
    build: ./frontend
    ports:
      - <host-port>:<container-port> # according to frontend app
    depends_on:
      - <name-of-backend-service>
    environment:
      - BACKEND_URL=http://<name-of-backend-service>:<container-port-of-backend-service>

```
- extend the `compose.yml` file built above by adding a new service
- start your new docker compose stack in the background
- verify that all your containers are up and running
- now connect to your frontend web app with the browser and play with it
- stop and remove your stack of containers

## Step 9 - Optional: Developer Setup
- you realize that you need to work on further features of your app and you need to experiment with a running Redis instance
- change your `compose.yml` file for the frontend service such that the code from the `frontend` directory is mounted into the container into the directory to which you set your `WORKDIR` (thus overlaying the code added during the build of the container)
- hint: add the following configuration to your frontend service definition
```yaml
    volumes:
      - ./frontend:/app
```
- verify that your setup is indeed suitable for development by changing files in your app (e.g. HTML code in `fronten/templatex/index.html`) and reloading the page in the browser (note that this requires, that your working directory still contains a local copy of the `node_modules` directory created during step 3 above)
