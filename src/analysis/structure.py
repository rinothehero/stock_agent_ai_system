import pandas as pd
import numpy as np

class StructureAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        if '고가' in self.df.columns and '저가' in self.df.columns:
            self.high_col = '고가'
            self.low_col = '저가'
        elif 'High' in self.df.columns and 'Low' in self.df.columns:
            self.high_col = 'High'
            self.low_col = 'Low'
        else:
            # Fallback if only Close is available, though inaccurate for true High/Low analysis
            self.high_col = '종가' if '종가' in self.df.columns else 'Close'
            self.low_col = '종가' if '종가' in self.df.columns else 'Close'

    def find_peaks_and_troughs(self, window=5):
        """
        Identify local peaks (Highs) and troughs (Lows).
        """
        # We can use a rolling window to find local min/max
        # However, a simple approach is checking if a point is higher than n neighbors
        
        # Using scipy.signal.argrelextrema is common, but let's stick to pandas/numpy for simplicity and speed
        # or implement a simple pivot detection.
        
        # "Fractals" approach or simple rolling max/min check
        
        highs = self.df[self.high_col]
        lows = self.df[self.low_col]
        
        # A simple vectorization:
        # Peak: current > prev(n) ... and current > next(n)
        # But we don't have future data for the latetst candle easily if we want real-time-ish.
        # But for historical analysis, we can look ahead.
        
        # Let's use a rolling center window.
        
        self.df['is_high_pivot'] = (highs == highs.rolling(window=window*2+1, center=True).max())
        self.df['is_low_pivot'] = (lows == lows.rolling(window=window*2+1, center=True).min())
        
        return self.df

    def check_dow_trend_reversal(self):
        """
        Detects if the recent structure changed from Downtrend (LH, LL) to Reversal (HH or HL).
        Reversal Signal:
        1. Price breaks above previous Lower High (High > Prev High) -> Break of Structure (BOS) / Change of Character (CHoCH)
        2. Price forms a Higher Low after a Low.
        """
        # Get pivots
        if 'is_high_pivot' not in self.df.columns:
            self.find_peaks_and_troughs()
            
        pivots = self.df[(self.df['is_high_pivot']) | (self.df['is_low_pivot'])].copy()
        
        if len(pivots) < 4:
            return "Insufficient Data"
            
        # We need to look at the sequence of Highs and Lows
        last_pivots = pivots.tail(6) # Get last few pivots
        
        # Logic is tricky to generalize perfectly without noise, but let's try strict definition
        # Identify the last High and last Low pivots
        last_highs = pivots[pivots['is_high_pivot']]
        last_lows = pivots[pivots['is_low_pivot']]
        
        if len(last_highs) < 2 or len(last_lows) < 2:
            return "Insufficient Pivots", None
            
        curr_high_val = last_highs[self.high_col].iloc[-1]
        prev_high_val = last_highs[self.high_col].iloc[-2]
        curr_high_date = last_highs.index[-1]
        
        curr_low_val = last_lows[self.low_col].iloc[-1]
        prev_low_val = last_lows[self.low_col].iloc[-2]
        curr_low_date = last_lows.index[-1]
        
        # Trend classification
        trend_signal = "Neutral"
        signal_date = None
        
        # 1. Higher High (Potential Bullish Reversal if coming from downtrend)
        if curr_high_val > prev_high_val:
            trend_signal = "Higher High (Bullish Base)"
            signal_date = curr_high_date
            
        # 2. Higher Low (Confirmed uptrend support)
        if curr_low_val > prev_low_val:
             if trend_signal == "Higher High (Bullish Base)":
                 trend_signal = "Uptrend Confirmed (HH + HL)"
                 # Usually the confirmation is the latest of the two
                 signal_date = max(curr_high_date, curr_low_date)
             else:
                 trend_signal = "Higher Low (Potential Reversal)"
                 signal_date = curr_low_date
                 
        # 3. Check for Downtrend
        if curr_high_val < prev_high_val and curr_low_val < prev_low_val:
            trend_signal = "Downtrend (LH + LL)"
            signal_date = max(curr_high_date, curr_low_date)
            
        return trend_signal, signal_date
