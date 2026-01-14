from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import os
import sys

# Add src to path if needed for imports working from different contexts
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import get_binance_client, logger
from src.market_orders import place_market_order
from src.limit_orders import place_limit_order
from src.advanced.oco import place_oco_orders
from src.advanced.twap import execute_twap
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Binance Bot API")

# Allow CORS for React app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MarketOrderRequest(BaseModel):
    symbol: str
    side: str
    quantity: float

class LimitOrderRequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    price: float

class OCORequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    tp_price: float
    sl_price: float

class TWAPRequest(BaseModel):
    symbol: str
    side: str
    total_quantity: float
    chunks: int
    interval: int

@app.get("/")
def read_root():
    return {"status": "running"}

@app.get("/account")
def get_account_info():
    try:
        client = get_binance_client()
        info = client.futures_account()
        # Filter for assets with balance > 0 to keep it clean
        assets = [a for a in info['assets'] if float(a['walletBalance']) > 0]
        return {"assets": assets, "positions": info['positions']}
    except Exception as e:
        logger.error(f"Error fetching account info: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/order/market")
def create_market_order(order: MarketOrderRequest):
    result = place_market_order(order.symbol, order.side, order.quantity)
    if result:
        return result
    raise HTTPException(status_code=400, detail="Order failed")

@app.post("/order/limit")
def create_limit_order(order: LimitOrderRequest):
    result = place_limit_order(order.symbol, order.side, order.quantity, order.price)
    if result:
        return result
    raise HTTPException(status_code=400, detail="Order failed")

@app.post("/order/oco")
def create_oco_order(order: OCORequest):
    result = place_oco_orders(order.symbol, order.side, order.quantity, order.tp_price, order.sl_price)
    if result:
        return {"status": "Batch sent", "details": str(result)} # Result might be a list
    raise HTTPException(status_code=400, detail="Order failed")

@app.post("/order/twap")
def create_twap_order(order: TWAPRequest, background_tasks: BackgroundTasks):
    # TWAP takes time, so we run it in background
    background_tasks.add_task(execute_twap, order.symbol, order.side, order.total_quantity, order.chunks, order.interval)
    return {"status": "TWAP started in background"}

@app.get("/logs")
def get_logs():
    log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'bot.log')
    if os.path.exists(log_file):
        with open(log_file, 'r') as f:
            # Return last 100 lines
            lines = f.readlines()
            return {"logs": lines[-100:]}
    return {"logs": []}
