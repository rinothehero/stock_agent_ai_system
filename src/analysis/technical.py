import pandas as pd
import ta
import numpy as np

class TechnicalAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        if '종가' in self.df.columns:
            self.close_col = '종가'
        elif 'Close' in self.df.columns:
            self.close_col = 'Close'
        else:
            raise ValueError("DataFrame must contain '종가' or 'Close' column")

    def add_moving_averages(self, windows=[20, 60, 120, 200]):
        for window in windows:
            self.df[f'MA_{window}'] = ta.trend.SMAIndicator(close=self.df[self.close_col], window=window).sma_indicator()
        return self.df

    def check_golden_cross(self, short_window=20, long_window=60):
        # Requires MA columns to be present
        if f'MA_{short_window}' not in self.df.columns:
            self.add_moving_averages(windows=[short_window])
        if f'MA_{long_window}' not in self.df.columns:
            self.add_moving_averages(windows=[long_window])
            
        short_ma = self.df[f'MA_{short_window}']
        long_ma = self.df[f'MA_{long_window}']
        
        # Check if Short MA crossed above Long MA recently (e.g., today or yesterday)
        # We look for a state where yesterday Short < Long AND today Short > Long
        prev_short = short_ma.shift(1)
        prev_long = long_ma.shift(1)
        
        self.df['Golden_Cross'] = (prev_short <= prev_long) & (short_ma > long_ma)
        
        # Find the last date where Golden_Cross is True
        crosses = self.df[self.df['Golden_Cross']]
        if not crosses.empty:
            last_cross_date = crosses.index[-1]
            return True, last_cross_date
        return False, None

    def check_price_over_ma(self, ma_window=200):
        if f'MA_{ma_window}' not in self.df.columns:
            self.add_moving_averages(windows=[ma_window])
        
        current_price = self.df[self.close_col].iloc[-1]
        current_ma = self.df[f'MA_{ma_window}'].iloc[-1]
        
        return current_price >= current_ma if not pd.isna(current_ma) else False

    def add_rsi(self, window=14):
        self.df['RSI'] = ta.momentum.RSIIndicator(close=self.df[self.close_col], window=window).rsi()
        return self.df

    def add_macd(self):
        macd = ta.trend.MACD(close=self.df[self.close_col])
        self.df['MACD'] = macd.macd()
        self.df['MACD_Signal'] = macd.macd_signal()
        self.df['MACD_Diff'] = macd.macd_diff()
        return self.df

    def detect_bullish_divergence_rsi(self, window=14, lookback=20):
        """
        Detects Bullish Divergence in RSI:
        Price is making Lower Lows, but RSI is making Higher Lows.
        """
        if 'RSI' not in self.df.columns:
            self.add_rsi(window)
        
        # Simple heuristic implementation:
        # 1. Identify local minima in Price over the lookback period
        # 2. Identify local minima in RSI over the same period
        # 3. Compare the last two significant minima
        
        # Note: robust divergence detection is complex. 
        # Here we check a simplified condition:
        # Price Min(t2) < Price Min(t1) AND RSI Val(t2) > RSI Val(t1)
        # where t2 is recent, t1 is previous.
        
        subset = self.df.iloc[-lookback:].copy()
        
        # Find index of minimum price
        min_price_idx = subset[self.close_col].idxmin()
        min_price = subset[self.close_col].min()
        
        # Check RSI at that minimum price point
        rsi_at_min_price = subset.loc[min_price_idx, 'RSI']
        
        # Find index of minimum RSI
        min_rsi_idx = subset['RSI'].idxmin()
        min_rsi = subset['RSI'].min()
        
        # If the minimum price occurred AFTER the minimum RSI, 
        # and RSI at minimum price is higher than minimum RSI -> Divergence
        # This means price went lower (to min_price), but RSI stayed higher than its own previous low (min_rsi)
        
        if min_price_idx > min_rsi_idx:
            # Ensure the difference is significant enough to be considered valid
            if rsi_at_min_price > min_rsi + 2.0: # Arbitrary threshold
                return True
                
        return False
