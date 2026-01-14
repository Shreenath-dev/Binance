import argparse
import time
from binance.enums import *
from binance.exceptions import BinanceAPIException

if __name__ == "__main__" and __package__ is None:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.utils import get_binance_client, logger

def execute_twap(symbol, side, total_quantity, chunks, interval_seconds):
    """
    Executes a TWAP (Time-Weighted Average Price) strategy.
    
    Args:
        symbol (str): Trading pair
        side (str): 'BUY' or 'SELL'
        total_quantity (float): Total amount to trade
        chunks (int): Number of splits
        interval_seconds (int): Time between orders
    """
    try:
        client = get_binance_client()
        chunk_size = total_quantity / chunks
        side_enum = SIDE_BUY if side.upper() == 'BUY' else SIDE_SELL
        
        logger.info(f"Starting TWAP: {side_enum} {total_quantity} {symbol} in {chunks} chunks every {interval_seconds}s.")
        print(f"Starting TWAP Strategy: {chunks} orders of {chunk_size} {symbol}")
        
        for i in range(chunks):
            logger.info(f"TWAP Chunk {i+1}/{chunks}")
            
            # Place Market Order for chunk
            order = client.futures_create_order(
                symbol=symbol,
                side=side_enum,
                type=ORDER_TYPE_MARKET,
                quantity=chunk_size
            )
            
            msg = f"Chunk {i+1} executed: ID {order['orderId']} Price: {order.get('avgPrice', 'Market')}"
            logger.info(msg)
            print(msg)
            
            if i < chunks - 1:
                time.sleep(interval_seconds)
                
        logger.info("TWAP Strategy Completed.")
        print("TWAP Completed.")
        
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception: {e}")
        print(f"Error: {e}")
    except Exception as e:
        logger.error(f"Unexpected Error: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Execute TWAP Strategy")
    parser.add_argument("symbol", type=str)
    parser.add_argument("side", type=str, choices=["BUY", "SELL"])
    parser.add_argument("total_quantity", type=float)
    parser.add_argument("chunks", type=int)
    parser.add_argument("interval", type=int, help="Interval in seconds")
    
    args = parser.parse_args()
    execute_twap(args.symbol, args.side, args.total_quantity, args.chunks, args.interval)
