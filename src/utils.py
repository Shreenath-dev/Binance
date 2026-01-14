import logging
import os
from binance.client import Client
from binance.enums import *
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Logger Configuration
def setup_logger(name='binance_bot', log_file='src/bot.log'):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # File Handler
        fh = logging.FileHandler(log_file)
        fh.setFormatter(formatter)
        logger.addHandler(fh)
        
        # Console Handler
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    return logger

logger = setup_logger()

def get_binance_client(testnet=True):
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        logger.error("API credentials not found. Please set BINANCE_API_KEY and BINANCE_API_SECRET.")
        # For testing purposes without keys, we might want to return None or raise
        # But failing gracefully is better for the CLI prompt.
        raise ValueError("Environment variables BINANCE_API_KEY and BINANCE_API_SECRET must be set.")

    client = Client(api_key, api_secret, testnet=testnet)
    return client
