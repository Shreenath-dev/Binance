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
    try:
        client = get_binance_client()
        entry_side = SIDE_BUY if side.upper() == 'BUY' else SIDE_SELL
        exit_side = SIDE_SELL if entry_side == SIDE_BUY else SIDE_BUY
        
        logger.info(f"Placing OCO (TP/SL) for {symbol}. Entry was {side}. Exit will be {exit_side}.")
        
        ticker = client.futures_symbol_ticker(symbol=symbol)
        current_price = float(ticker['price'])
        print(f"Current Price for validation: {current_price}")

        if side.upper() == 'BUY':
            if tp_price <= current_price:
                raise ValueError(f"Invalid TP: For BUY, Take Profit ({tp_price}) must be > Current Price ({current_price})")
            if sl_price >= current_price:
                raise ValueError(f"Invalid SL: For BUY, Stop Loss ({sl_price}) must be < Current Price ({current_price})")
        elif side.upper() == 'SELL':
            if tp_price >= current_price:
                raise ValueError(f"Invalid TP: For SELL, Take Profit ({tp_price}) must be < Current Price ({current_price})")
            if sl_price <= current_price:
                raise ValueError(f"Invalid SL: For SELL, Stop Loss ({sl_price}) must be > Current Price ({current_price})")

        
        batch_orders = [
            {
                'symbol': symbol,
                'side': exit_side,
                'type': 'TAKE_PROFIT_MARKET', 
                'stopPrice': str(tp_price),
                'quantity': str(quantity),
                'reduceOnly': 'true',
                'timeInForce': TIME_IN_FORCE_GTC
            },
            {
                'symbol': symbol,
                'side': exit_side,
                'type': 'STOP_MARKET',
                'stopPrice': str(sl_price),
                'quantity': str(quantity),
                'reduceOnly': 'true',
                'timeInForce': TIME_IN_FORCE_GTC
            }
        ]
        
        response = client.futures_place_batch_order(batchOrders=batch_orders)
        
        success_count = sum(1 for r in response if 'orderId' in r)
        logger.info(f"OCO Batch processed. {success_count}/{len(response)} orders placed successfully.")
        
        for r in response:
            if 'orderId' in r:
                print(f"Order Placed: {r['type']} ID: {r['orderId']}")
            else:
                error_msg = r.get('msg', 'Unknown Error')
                error_code = r.get('code', 0)
                print(f"Error placing order: {error_msg} (Code: {error_code})")
                logger.error(f"Error in batch: {r}")
                
                if error_code == -2021:
                    logger.warning("HINT: 'Order would immediately trigger' usually means your Trigger Price is on the wrong side of the Current Price for this order type.")
                    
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
