import argparse
import time
from binance.enums import *
from binance.exceptions import BinanceAPIException

if __name__ == "__main__" and __package__ is None:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.utils import get_binance_client, logger

def execute_grid_strategy(symbol, quantity_per_grid, grid_levels, lower_price, upper_price):
    try:
        client = get_binance_client()
        logger.info(f"Starting Grid Strategy: {symbol} Range[{lower_price}-{upper_price}] Levels: {grid_levels}")
        
        price_step = (upper_price - lower_price) / (grid_levels - 1)
        
        current_price = float(client.futures_symbol_ticker(symbol=symbol)['price'])
        print(f"Current Price: {current_price}")
        
        orders_placed = []
        
        for i in range(grid_levels):
            price_level = lower_price + (i * price_step)
            price_level = float(f"{price_level:.2f}") 
            
            if price_level < current_price:
                side = SIDE_BUY
                logger.info(f"Placing Buy Grid @ {price_level}")
            else:
                side = SIDE_SELL
                logger.info(f"Placing Sell Grid @ {price_level}")
                
            try:
                order = client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type=ORDER_TYPE_LIMIT,
                    timeInForce=TIME_IN_FORCE_GTC,
                    quantity=quantity_per_grid,
                    price=price_level
                )
                orders_placed.append(order)
                print(f"Grid Order: {side} @ {price_level}")
            except BinanceAPIException as e:
                logger.error(f"Failed to place grid order at {price_level}: {e}")
        
        logger.info(f"Grid Strategy Initialized. {len(orders_placed)} orders placed.")
        return orders_placed
        
    except Exception as e:
        logger.error(f"Grid Strategy Error: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Execute Grid Strategy (Initial Placement)")
    parser.add_argument("symbol", type=str)
    parser.add_argument("quantity_per_grid", type=float)
    parser.add_argument("grid_levels", type=int)
    parser.add_argument("lower_price", type=float)
    parser.add_argument("upper_price", type=float)
    
    args = parser.parse_args()
    execute_grid_strategy(args.symbol, args.quantity_per_grid, args.grid_levels, args.lower_price, args.upper_price)
