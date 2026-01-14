import argparse
import sys
from binance.enums import *
from binance.exceptions import BinanceAPIException

if __name__ == "__main__" and __package__ is None:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.utils import get_binance_client, logger

def place_stop_limit_order(symbol, side, quantity, price, stop_price):
    try:
        client = get_binance_client()
        side_enum = SIDE_BUY if side.upper() == 'BUY' else SIDE_SELL
        
        logger.info(f"Attempting Stop-Limit Order: {side_enum} {quantity} {symbol}. Stop: {stop_price}, Limit: {price}")
        
        order = client.futures_create_order(
            symbol=symbol,
            side=side_enum,
            type=ORDER_TYPE_STOP, 
            timeInForce=TIME_IN_FORCE_GTC,
            quantity=quantity,
            price=price,
            stopPrice=stop_price
        )
        
        logger.info(f"Stop-Limit Order Placed: {order['orderId']}")
        print(f"Order Placed: {order}")
        return order
        
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception: {e}")
        print(f"Error: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected Error: {e}")
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a Stop-Limit Order")
    parser.add_argument("symbol", type=str)
    parser.add_argument("side", type=str, choices=["BUY", "SELL"])
    parser.add_argument("quantity", type=float)
    parser.add_argument("price", type=float, help="Limit Price")
    parser.add_argument("stop_price", type=float, help="Trigger Price")
    
    args = parser.parse_args()
    place_stop_limit_order(args.symbol, args.side, args.quantity, args.price, args.stop_price)
