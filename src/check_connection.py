
import sys
import os
from binance.exceptions import BinanceAPIException

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils import get_binance_client, logger

def test_connection():
    print("Testing connection to Binance Futures Testnet...")
    try:
        client = get_binance_client()
        info = client.futures_account()
        print("\nSUCCESS: Connection Established!")
        print(f"Can Trade: {info.get('canTrade')}")
        
        print("\nAsset Balances (> 0):")
        has_funds = False
        for asset in info['assets']:
            if float(asset['walletBalance']) > 0:
                print(f"- {asset['asset']}: {asset['walletBalance']}")
                has_funds = True
        
        if not has_funds:
            print("WARNING: No funds found in Futures Wallet. You may need to faucet some USDT.")
        
        return True

    except BinanceAPIException as e:
        print(f"\nFAILED: Binance API Error: {e}")
        return False
    except Exception as e:
        print(f"\nFAILED: Unexpected Error: {e}")
        return False

if __name__ == "__main__":
    test_connection()
