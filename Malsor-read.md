In step 5, do this on POWERSHELL, different commands are used on bash: 
    docker run --rm -it `
    --name python-app `
    -p 8000:8000 `
    -v ${PWD}:/app `
    python:3.14.1 bash

- The command used to start the interactive docker container based on the python image. We use this one so we can expose the port to be of use.


Inside the interactive shell: pip install -r requirements.txt -used to install dependencies 

 After installing the dependencies, you run this command: uvicorn main:app --host 0.0.0.0 --port 8000
 After running the command, open http://localhost:8000 in your browser, the link provided in the terminal will probably not work. For the fastAPI docs: http://localhost:8000/docs
 After you finish these steps, terminate the interpreter with Ctrl+C, and then exit and remove the container
 STEP 5-FINISHED

STEP 6
1. We create a Dockerfile in the main directory, with this content: 
    # Use the Python image version you used earlier
    FROM python:3.14.1

    # 1. Set working directory
    WORKDIR /app

    # 2. Copy requirements.txt into the workdir
    COPY requirements.txt .

    # 3. Install dependencies
    RUN pip install --no-cache-dir -r requirements.txt

    # 4. Copy main.py into the workdir
    COPY main.py .

    # (Optional but recommended: if you have more files, copy them)
    # COPY . .

    # 5. Run the application using uvicorn
    CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

2. To build the Docker image: docker build -t my-fastapi-app .
After running this command, we have created a new image, we verify by running docker images, and we can see the new image with the name we assigned to it.
    1.Now we create a new container as instructed in the files, for which we use this command: docker run -d --name fastapi-test -p 8000:8000 my-fastapi-app 
    This container will be ran in the background( -d), with the name fastapi-test 
    2. docker logs fastapi-test -We use this command to inspect the logs, it shoukld give an input like this: 
                        INFO:     Started server process [1]
                        INFO:     Waiting for application startup.
                        INFO:     Application startup complete.
                        INFO:     Uvicorn running on http://0.0.0.0:8000
    
    3.http://localhost:8000  -Open the browser, check and then after checking exit the container, stop and remove it:
    docker stop fastapi-test
    docker rm fastapi-test
    4. Remove the image we generated: docker rmi my-fastapi-app
        You can check if it is deleted by running docker images, and seeing if it is still there.
STEP 6-FINISHED

STEP 7

We have to make changes to compose.yml, this is the new code, with explanation for each part: 
services:
  todo-app:
    image: redis:8.4.0
    ports:
      - "6379:6379"

  backend:
    build: .                     # Directory containing your Dockerfile, in this case       this one
    ports:
      - "8000:8000"              # Map container port 8000 to host port 8000
    depends_on:
      - todo-app                 # Ensure Redis starts first
    environment:
      - REDIS_HOST=todo-app      # Use the Redis service name as host

    2. After pasting the code, we build the app using: docker compose up -d --build
    Now both containers have been ran (todo-app and backend).
    http://localhost:8000
    http://localhost:8000/docs
    You can use the app and add values. 
    To access the database we need to nw the container's name, so we can run docker ps and find the name there, in my case the command is : docker exec -it python-todo-skeleton-todo-app-1 redis-cli. My container name is python-todo-skeleton-todo-app-1, if yours is different check with docker ps.
    Now you can interact with the database, check keys, add data, test your backend communication.
    Then, exit the redis cli and container as instructed from the professor.
    Command: docker compose down

STEP 7 FINISHED

STEP 8
    1.Create a new Dockerfile inside frontend folder, with the following content: 
        # Use Python image
            FROM python:3.14.1

            # Set working directory inside the container
            WORKDIR /app

            # Copy and install dependencies
            COPY requirements.txt .
            RUN pip install --no-cache-dir -r requirements.txt

            # Copy frontend app code
            COPY . .

            # Expose the port your frontend uses (e.g., 8500 if using Streamlit, or 8001)
            EXPOSE 8500

            # Command to run your frontend app
            # Adjust according to your frontend app (uvicorn, streamlit, etc.)
            CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8500"]

        NOTES:
        WORKDIR /app → where the app lives inside the container

        EXPOSE 8500 → container port frontend listens on

        CMD → command to run the frontend

        Make sure you adjust main:app and port depending on your frontend framework (FastAPI, Streamlit, Flask, etc.)

    2.Go into compose.yml, and update the code with the new service for frontend: services:
  todo-app:
    image: redis:8.4.0
    ports:
      - "6379:6379"

    backend:
        build: .
        ports:
        - "8000:8000"
        depends_on:
        - todo-app
        environment:
        - REDIS_HOST=todo-app

    frontend:
        build: ./frontend                     # Dockerfile in frontend folder
        ports:
        - "8500:8500"                       # host:container port
        depends_on:
        - backend                            # frontend waits for backend
        volumes:
        - ./frontend:/app                     # map frontend folder from host to container
        environment:
        - BACKEND_URL=http://backend:8000    # frontend can reach backend inside docker network
    
    3.Start a new compose: docker compose up -d --build
    

 





    






    






 
 
