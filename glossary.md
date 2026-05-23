## FASTAPI :

### Lifespan: 
life span is a function inside a synchoronized context manager (from fastapi) -- this technique is used when we have models or dependencies that we need to use in specific endpoints .. so instead of loading them everytime an endpoint gets triggered we have this model loaded during startup of the server .. and delete them ehwn the service shuts down

### Request 

used along with lifespan - its used to handle request the model from its loaded (app.state.model) so e import the request (from the fastapi) inside the endpoint we call request to get the model loaded in th lifespan.

### Pydantic 

used to give us the ability to validates the data type - data constraints for requests and reponses.

### Uvicorn and Gunicorn
uvicorn is the main web server for FastApi - it means one server processes all the requests.. gunicorn means a superviose gunicorn and many workers as uvicorn .. this is usually happend when we containerize the application. 




## Docker : 

### Image: 
the virtual computer you want to build in order to get the application to run anywhere (docker build)

### Container: 
is an instance of the image you built (docker run - the image you built)

### ,Dockerignore:
is a file we use to ignore specific files from getting copied to the virtual cimputer (image) -- these files you dont need them to run the application

### MultiStage build:
Multi Stage build is a technique we use to get rid of the cache data installed and downloaded during setting up the evironment of the image -- so we divid the building file (Dockerfile) into two stages building where we build and then we copy only the important libraries and its main dependencies to the other stage .. so we kinda create two images one for installing and setting up and the other one for running 

### Non - Root User:
root user has all the autorization in the image (altering and deleting) non root user will prevent giving all the autorization to someone.

### VENV 
we create a virtual env where we need to install all the dependencies .. we create this venv at the building stage -- the second stage we will copy whtever in this venv (important ones) to the other stage

### PATH 
here we define the path and we make sure its not in quotations so that to give it the ability to expanded in order to have access to important commands like useradd and apt-get ...etc



## Testing :

### pytest: 
library we use for testing python files 

### TestClient:
is the first part of the testing flow (RRANGE) -- the testclient is the one responsible from acting - sending - and recieving the reponse .. 

### ARRANGE - ACT - ASSERT (testing flow points)
ARRANGE -- create a testing client 
ACT -- Send a request and get a response 
ASSERT -- make sure that everything is well or something is broken

### fixture scope and Dependency Injection 

- Fixture = the function that builds and provides a thing (your client). The @pytest.fixture decorator marks it.
- Fixture scope = how often the fixture runs (function = per-test, session = once for all). This is not dependency injection. It's a separate setting.
- Dependency injection = how a test receives the fixture: the test declares a parameter with the fixture's name, and pytest matches the name and supplies it. The name is the wire.