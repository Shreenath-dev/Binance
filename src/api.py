from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import get_binance_client, logger
from src.market_orders import place_market_order
from src.limit_orders import place_limit_order
from src.advanced.oco import place_oco_orders
from src.advanced.twap import execute_twap
from src.advanced.stop_limit import place_stop_limit_order
from src.advanced.grid import execute_grid_strategy
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Binance Bot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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

class StopLimitRequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    price: float
    stop_price: float

class GridRequest(BaseModel):
    symbol: str
    quantity_per_grid: float
    grid_levels: int
    lower_price: float
    upper_price: float

@app.get("/")
def read_root():
    return {"status": "running"}

@app.get("/account")
def get_account_info():
    try:
        client = get_binance_client()
        info = client.futures_account()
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

@app.post("/order/stop-limit")
def create_stop_limit_order(order: StopLimitRequest):
    result = place_stop_limit_order(order.symbol, order.side, order.quantity, order.price, order.stop_price)
    if result:
        return result
    raise HTTPException(status_code=400, detail="Order failed")

@app.post("/order/oco")
def create_oco_order(order: OCORequest):
    result = place_oco_orders(order.symbol, order.side, order.quantity, order.tp_price, order.sl_price)
    if result:
        return {"status": "Batch sent", "details": str(result)}
    raise HTTPException(status_code=400, detail="Order failed")

@app.post("/order/twap")
def create_twap_order(order: TWAPRequest, background_tasks: BackgroundTasks):
    try:
        get_binance_client() 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    background_tasks.add_task(execute_twap, order.symbol, order.side, order.total_quantity, order.chunks, order.interval)
    return {"status": "TWAP started in background"}

@app.post("/order/grid")
def create_grid_strategy(order: GridRequest):
    result = execute_grid_strategy(order.symbol, order.quantity_per_grid, order.grid_levels, order.lower_price, order.upper_price)
    if result is not None:
         return {"status": "Grid initialized", "orders_placed": len(result)}
    raise HTTPException(status_code=400, detail="Grid Strategy failed")

@app.get("/logs")
def get_logs():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    log_file = os.path.join(project_root, 'bot.log')
    
    if os.path.exists(log_file):
        with open(log_file, 'r') as f:
            lines = f.readlines()
            return {"logs": lines[-100:]}
    return {"logs": []}
