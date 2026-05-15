## Project 1 — [CORE] Containerized Sentiment API

- **Goal:** Take the existing sentiment analysis Streamlit app, refactor into a proper FastAPI service in Docker.
- **What you'll learn:** REST API design, Pydantic schemas, Docker fundamentals, environment isolation, health checks, structured logging.
- **Stack:** FastAPI · Pydantic · Docker · uvicorn · pytest · loguru
- **Cloud target:** Local
- **GRC angle:** One-page **model card** (model name, version, training data summary, intended use, known limitations, metrics). Reusable template.
- **Time:** ~10 hrs
- **Deliverable:** GitHub repo with Dockerfile, README, model card, working `/predict` endpoint. **Portfolio piece #1.**
- **[VARIATION]** After it works: rebuild the Dockerfile as multi-stage, add a non-root user, swap uvicorn for gunicorn+uvicorn workers. Same project, different production posture.

