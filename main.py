import os
from fastapi import FastAPI, Request
from fastapi.responses import Response
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import httpx
import requests
from fastapi.responses import JSONResponse, PlainTextResponse
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# -------------------------
# Rate Limiter Setup
# -------------------------
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda request, exc: Response(
    content='{"detail": "Rate limit exceeded"}',
    status_code=429,
    media_type="application/json"
))

# -------------------------
# Service URLs
# -------------------------
PARAPHRASING_SERVICE = os.getenv("PARAPHRASING_SERVICE_URL")
SUMMARIZATION_SERVICE = os.getenv("SUMMARIZATION_SERVICE_URL")

# -------------------------
# Shared HTTP Client
# -------------------------
client = httpx.AsyncClient(timeout=30.0)

# -------------------------
# Health Check
# -------------------------
@app.get("/health")
async def health():
    return {"status": "ok"}

# -------------------------
# Proxy Logic
# -------------------------


client = httpx.AsyncClient(timeout=65.0)
@limiter.limit("5/minute")
@app.api_route("/api/v1/{full_path:path}", methods=["POST"])
async def proxy(full_path: str, request: Request):
    if full_path.startswith("paraphrase"):
        target = PARAPHRASING_SERVICE
    elif full_path.startswith("summarize"):
        target = SUMMARIZATION_SERVICE
    else:
        return JSONResponse(status_code=404, content={"detail": "Service not found"})

    url = f"{target}/api/v1/{full_path}"

    try:
        body = await request.json()  # forward client JSON body
    except Exception:
        body = None

    # Forward the request to the deployed service
    try:
        resp = await client.post(url, json=body)
        
        # Try returning JSON
        try:
            return JSONResponse(status_code=resp.status_code, content=resp.json())
        except Exception:
            # fallback for non-JSON
            return PlainTextResponse(status_code=resp.status_code, content=resp.text)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})