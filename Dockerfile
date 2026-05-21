## STAGE.1 -- Builder

FROM python:3.11-slim AS builder

#create Environment
RUN python -m venv /opt/venv

#point the path
ENV PATH=/opt/venv/bin:$PATH

# install the libraries (we copy the requirments.txt to the directory first)
# Note that libraries will get installed in opt/venv --> inclding cache that we will get rid off later 
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt 

## STAGE.2

FROM python:3.11-slim

WORKDIR /app

# This line will copy all the installed libraries and leaves the crufts behind
COPY --from=builder /opt/venv /opt/venv

#point the path
ENV PATH=/opt/venv/bin:$PATH

COPY . .

RUN useradd -m nonroot

USER nonroot


EXPOSE 8000

CMD ["gunicorn", "app:app", "--workers", "2", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
