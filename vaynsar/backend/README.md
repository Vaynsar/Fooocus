VAYNSAR Backend

- Run locally: `uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
- Health check: GET /health
- Chat: POST /chat { message, session_id? }
