# Sentiment Classification API

  
A containerized Sentiment REST API that has been built using a hugging face pretrained model for sentiment classification - the model got trained on a massive tweets. 
  
  

## What It Does

This is an HTTP API, containerized with Docker
  
#### The model Name :
RoBERTa-base model trained on ~124M tweets from January 2018 to December 2021


#### Input : 
Text 

    {"text":"message"}
#### output

    {"score":score, "label":"label"}
   label can be : Positive - Negative - Neutral

### Example

Request : `{
  "text": "Hello, i didnt pass the exam , but im happy because my friend did"
}`

Reponse : 
```json
{
  "label": "Positive",
  "score": 0.9161190390586853
}
```
  
  

## Tech Stack

  

 HuggingFace, FastAPI, PyTorch, Transformers, Docker, gunicorn/uvicorn, pytest. 

  
  
## Project Structure

app.py ---> the main file that runs the application
predict.py ---> a script to run a single sentiment classification
loader.py ---> load the model and its dependencies (Tokenizer , and config) - as the model got downloaded locally -- it loads them and serves them to the FastApi Lifespan
schemas.py ---> Defenition of data Validation 
download_model.py ---> download the model locally from HuggingFace Hub
Dockerfile ---> image building layers
requirements.txt ----> the Libraries required to run the service
test_app.py ---> Application Testing script

  
  

## Setup & Running

  

### Option A — Local (without Docker)

1. `conda activate <your environment>`

2. `pip install -r requirements.txt`

3. `python3 download_model.py` (Once)

4. `uvicorn app:app --reload`

  
  

### Option B — Docker

1. `docker build -t sentiment-api .`

2. `docker run --rm -p 8000:8000 sentiment-api`
  
The model is included in the image automatically during `docker build` (it's copied from your local `models/` directory), so the Docker path needs no separate download step.

## API Usage

`POST /classify` — it takes a text and return a json file of the sentiment result as json 

`GET /health/live` — liveness of the server

`GET /health/ready` — readiness of the server to accept requests

`GET /` — landing page 


  
  

## Running the Tests

  

    pytest test_app.py

  
  

## Notes & Limitations

 Model loads into memory at startup, ~500MB; each gunicorn worker holds its own copy

