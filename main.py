import os
from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI(title="AI Forex Analyzer")

TWELVE_DATA_API_KEY = os.getenv("TWELVE_DATA_API_KEY")
ALLOWED_PAIRS = {"EUR/USD", "GBP/USD", "USD/JPY", "USD/CHF", "EUR/JPY", "AUD/USD"}

@app.get("/")
def root():
    return {"message": "AI Forex Analyzer API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/price")
async def get_price(pair: str = "EUR/USD"):
    normalized_pair = pair.strip().upper()
    if normalized_pair not in ALLOWED_PAIRS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported pair. Allowed: {sorted(ALLOWED_PAIRS)}",
        )

    if not TWELVE_DATA_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="TWELVE_DATA_API_KEY is not configured.",
        )

    url = "https://api.twelvedata.com/price"
    params = {"symbol": normalized_pair, "apikey": TWELVE_DATA_API_KEY}

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url, params=params)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to fetch price from provider.")

    data = response.json()
    if "price" not in data:
        raise HTTPException(status_code=502, detail=data.get("message", "Invalid provider response."))

    return {"pair": normalized_pair, "price": data["price"]}ssss