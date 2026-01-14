import argparse
import sys
from binance.enums import *
from binance.exceptions import BinanceAPIException

if __name__ == "__main__" and __package__ is None:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.utils import get_binance_client, logger

def place_oco_orders(symbol, side, quantity, tp_price, sl_price):
    """
    Places OCO-like orders (Take Profit and Stop Loss) for Binance Futures.
    Note: These are placed as reducer orders (ReduceOnly=True).
    
    Args:
        symbol (str): Trading pair
        side (str): 'BUY' or 'SELL' (Side of the ENTRY, so TP/SL will be opposite)
        quantity (float): Quantity
        tp_price (float): Take Profit Price
        sl_price (float): Stop Loss Price
    """
    try:
        client = get_binance_client()
        entry_side = SIDE_BUY if side.upper() == 'BUY' else SIDE_SELL
        exit_side = SIDE_SELL if entry_side == SIDE_BUY else SIDE_BUY
        
        logger.info(f"Placing OCO (TP/SL) for {symbol}. Entry was {side}. Exit will be {exit_side}.")
        
        # Batch orders
        batch_orders = [
            {
                'symbol': symbol,
                'side': exit_side,
                'type': ORDER_TYPE_TAKE_PROFIT_MARKET,
                'stopPrice': str(tp_price),
                'closePosition': 'true' # Closes entire position. Or use Quantity + reduceOnly='true'
            },
            {
                'symbol': symbol,
                'side': exit_side,
                'type': ORDER_TYPE_STOP_MARKET,
                'stopPrice': str(sl_price),
                'closePosition': 'true'
            }
        ]
        
        # Note: 'closePosition' is a simple way to exit. If specific quantity is needed:
        # 'quantity': str(quantity), 'reduceOnly': 'true'
        # I will use specific quantity to be precise as per the function signature, 
        # allowing for partial OCOs.
        
        batch_orders = [
            {
                'symbol': symbol,
                'side': exit_side,
                'type': ORDER_TYPE_TAKE_PROFIT, # Limit order for TP, or TAKE_PROFIT_MARKET. 
                                                # Let's use TAKE_PROFIT (Limit) for better fees/control usually, 
                                                # but prompt implies 'TP/SL simultaneously'.
                                                # Standard is usually STOP_MARKET and TAKE_PROFIT_MARKET for guaranteed fills in bots.
                                                # But let's use standard TAKE_PROFIT (Limit trigger) and STOP (Limit trigger) or Market.
                'price': str(tp_price),
                'stopPrice': str(tp_price), # For TAKE_PROFIT type, price and stopPrice are often same or spread.
                'quantity': str(quantity),
                'reduceOnly': 'true',
                'timeInForce': TIME_IN_FORCE_GTC
            },
            {
                'symbol': symbol,
                'side': exit_side,
                'type': ORDER_TYPE_STOP, # Stop Limit
                'price': str(sl_price),
                'stopPrice': str(sl_price),
                'quantity': str(quantity),
                'reduceOnly': 'true',
                'timeInForce': TIME_IN_FORCE_GTC
            }
        ]
        
        # Using futures_place_batch_order
        response = client.futures_place_batch_order(batchOrders=batch_orders)
        
        logger.info(f"OCO Orders Placed: {len(response)} orders sent.")
        for r in response:
            if 'orderId' in r:
                print(f"Order Placed: {r['type']} ID: {r['orderId']}")
            else:
                print(f"Error placing order: {r}")
                logger.error(f"Error in batch: {r}")
        return response

    except BinanceAPIException as e:
        logger.error(f"Binance API Exception: {e}")
        print(f"Error: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected Error: {e}")
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place OCO (TP/SL) Orders")
    parser.add_argument("symbol", type=str)
    parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Side of the ENTRY position (TP/SL will be opposite)")
    parser.add_argument("quantity", type=float)
    parser.add_argument("tp_price", type=float)
    parser.add_argument("sl_price", type=float)
    
    args = parser.parse_args()
    place_oco_orders(args.symbol, args.side, args.quantity, args.tp_price, args.sl_price)
