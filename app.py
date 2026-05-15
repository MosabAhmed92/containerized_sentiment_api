from fastapi import FastAPI, Request
from schemas import ClassifyRequest, ClassifyResponse
from contextlib import asynccontextmanager
from loader import load_model_tokenizer
from predict import predict_text
from loguru import logger
import time

model_path = "./models/classifier1"





@asynccontextmanager
async def lifespan(app : FastAPI):
    # before startup
    # 1- load the model, tokenizer, config
    logger.info("Server Starting ... ")
    start = time.perf_counter()
    model, tokenizer, config = load_model_tokenizer(path = model_path)
    duration_ms = (time.perf_counter() - start)
    logger.info(f"Model Loaded ... the Duration it took is {duration_ms} seconds")
    logger.info("Server Ready")
    app.state.model = model
    app.state.tokenizer = tokenizer
    app.state.config = config
    yield
    # Nothing to clean up — Python Grabage Collector handles model on shutdown




app = FastAPI(lifespan=lifespan)



@app.get("/")
def root():
    # friendly landing page — not part of the formal contract
    message = "Hello to the Sentiment Classification Tool"
    return message



@app.post("/classify", response_model=ClassifyResponse)
def classify(request : Request, request_body : ClassifyRequest):
    model = request.app.state.model
    tokenizer = request.app.state.tokenizer
    config = request.app.state.config
    label, score = predict_text(text = request_body.text, model = model, tokenizer = tokenizer, config = config)
    return ClassifyResponse(label = label, score = score)



@app.get("/health_check")
def status():
    return {"Status" : "Up and Running ... "}