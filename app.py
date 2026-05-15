from fastapi import FastAPI, Request, HTTPException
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
    logger.info("server_starting")
    start = time.perf_counter()
    model, tokenizer, config = load_model_tokenizer(path = model_path)
    duration_ms = (time.perf_counter() - start)
    logger.info("model_loaded", duration_ms = duration_ms)
    logger.info("server_ready")
    app.state.model = model
    app.state.tokenizer = tokenizer
    app.state.config = config
    yield
    # Nothing to clean up — Python Garbage Collector handles model on shutdown

app = FastAPI(lifespan=lifespan)


@app.get("/")
def root():
    # friendly landing page — not part of the formal contract
    message = "Hello to the Sentiment Classification Tool"
    return message

@app.post("/classify", response_model=ClassifyResponse)
def classify(request : Request, request_body : ClassifyRequest):
    start = time.perf_counter()
    try:
        model = request.app.state.model
        tokenizer = request.app.state.tokenizer
        config = request.app.state.config
        label, score = predict_text(text = request_body.text, model = model, tokenizer = tokenizer, config = config)
        duration_ms = (time.perf_counter() - start) * 1000
        logger.info("request_handled" ,duration_ms = duration_ms, text = request_body.text, label = label, score = score)
        return ClassifyResponse(label = label, score = score)
    except Exception as e :
            
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error("request_failed",duration_ms = duration_ms,  text = request_body.text, error = str(e))
            raise HTTPException(status_code=500, detail = "Prediction Failed. Try again later")

@app.get("/health/live")
def status_live():
    # liveness must not check the model. 
    # Liveness only answers: "is the process responding to HTTP at all?"
    return {"Status" : "Up and Running ... "}

@app.get("/health/ready")
def status_ready(request : Request):
    if request.app.state.model: 
        return {"Status" : "live and ready to serve "}
    else:
        raise HTTPException(status_code=503, detail = 'not ready')
    