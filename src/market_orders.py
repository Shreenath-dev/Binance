import sys
import argparse
from binance.enums import *
from binance.exceptions import BinanceAPIException
# Adjust path to allow import from utils if running as script
if __name__ == "__main__" and __package__ is None:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import get_binance_client, logger

def place_market_order(symbol, side, quantity):
    """
    Places a market order on Binance Futures Testnet.
    
    Args:
        symbol (str): Trading pair, e.g., 'BTCUSDT'
        side (str): 'BUY' or 'SELL'
        quantity (float): Amount to trade
    """
    try:
        client = get_binance_client()
        side_enum = SIDE_BUY if side.upper() == 'BUY' else SIDE_SELL
        
        logger.info(f"Attempting Market Order: {side_enum} {quantity} {symbol}")
        
        order = client.futures_create_order(
            symbol=symbol,
            side=side_enum,
            type=ORDER_TYPE_MARKET,
            quantity=quantity
        )
        
        logger.info(f"Market Order Placed Successfully: {order['orderId']}")
        print(f"Order Executed: {order}")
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
    parser = argparse.ArgumentParser(description="Place a Market Order on Binance Futures Testnet")
    parser.add_argument("symbol", type=str, help="Trading Pair (e.g., BTCUSDT)")
    parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Order Side")
    parser.add_argument("quantity", type=float, help="Quantity to trade")
    
    args = parser.parse_args()
    
    place_market_order(args.symbol, args.side, args.quantity)
