import pytest
from httpx import AsyncClient
from main import app
import os

PARAPHRASING_URL : str = os.getenv("PARAPHRASING_SERVICE_URL", "")
SUMMARIZATION_URL: str = os.getenv("SUMMARIZATION_SERVICE_URL", "")

@pytest.mark.asyncio
async def test_paraphrase_standard_integration():
    async with AsyncClient(base_url=PARAPHRASING_URL) as ac:
        payload = {"text": "Hello world"}
        response = await ac.post("/api/v1/paraphrase-standard", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "paraphrased_text" in data  # adjust to your service response

@pytest.mark.asyncio
async def test_summarize_detailed_integration():
    async with AsyncClient(base_url=SUMMARIZATION_URL) as ac:
        payload = {"text": "This is a test document."}
        response = await ac.post("/api/v1/summarize-detailed", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "summary" in data  # adjust to your service response
