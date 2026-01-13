from pykrx import stock
import pandas as pd
from datetime import datetime, timedelta

class DataFetcher:
    def __init__(self):
        pass

    def get_stock_ohlcv(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Fetches OHLCV data for a given ticker and date range.
        
        Args:
            ticker (str): Stock code (e.g., '005930').
            start_date (str): Start date in 'YYYYMMDD'.
            end_date (str): End date in 'YYYYMMDD'.
            
        Returns:
            pd.DataFrame: OHLCV data.
        """
        try:
            df = stock.get_market_ohlcv(start_date, end_date, ticker)
            return df
        except Exception as e:
            print(f"Error fetching OHLCV for {ticker}: {e}")
            return pd.DataFrame()

    def get_investor_trading_trend(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Fetches investor trading trend (breakdown by investor type) for a given ticker.
        
        Args:
            ticker (str): Stock code.
            start_date (str): Start date 'YYYYMMDD'.
            end_date (str): End date 'YYYYMMDD'.
            
        Returns:
            pd.DataFrame: DataFrame containing net buying amount by investor type.
        """
        try:
            # '순매수' (Net Buy) value by investor (default on='순매수')
            # Returns columns like ['기관합계', '기타법인', '개인', '외국인합계', '전체']
            df = stock.get_market_trading_value_by_date(start_date, end_date, ticker)
            return df
        except Exception as e:
            print(f"Error fetching investor trend for {ticker}: {e}")
            return pd.DataFrame()

    def get_stock_name(self, ticker: str) -> str:
        try:
            name = stock.get_market_ticker_name(ticker)
            return name
        except:
            return ticker
