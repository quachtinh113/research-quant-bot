import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime

def test_mt5_login():
    login = 206539306
    password = "87u3D1$6"
    server = "Exness-MT5Trial7"

    print(f"Initializing MT5...")
    if not mt5.initialize(login=login, password=password, server=server):
        print(f"initialize() failed, error code: {mt5.last_error()}")
        return

    print("Connected to MT5!")
    account_info = mt5.account_info()
    if account_info:
        print(f"Account: {account_info.login}, Server: {account_info.server}, Balance: {account_info.balance}")
    else:
        print("Failed to get account info")

    # Fetch some sample data for XAUUSD
    symbol = "XAUUSDm" # Exness often uses 'm' suffix for standard/mini accounts, let's try XAUUSD first
    print(f"Checking symbol {symbol}...")
    
    # Try just XAUUSD first if XAUUSDm fails
    symbol_info = mt5.symbol_info("XAUUSD")
    if symbol_info:
        symbol = "XAUUSD"
    elif mt5.symbol_info("XAUUSDm"):
        symbol = "XAUUSDm"
    else:
        print("Could not find XAUUSD or XAUUSDm")

    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_D1, 0, 5)
    if rates is not None and len(rates) > 0:
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        print(f"\nRecent D1 data for {symbol}:")
        print(df[['time', 'open', 'high', 'low', 'close']])
    else:
        print(f"Failed to fetch data for {symbol}, error: {mt5.last_error()}")

    mt5.shutdown()

if __name__ == "__main__":
    test_mt5_login()
