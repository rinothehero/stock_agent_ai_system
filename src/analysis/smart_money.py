import pandas as pd

class SmartMoneyAnalyzer:
    def __init__(self, investor_df: pd.DataFrame):
        self.df = investor_df.copy()
        # Ensure column names match pykrx output or map them
        # pykrx columns: ['기관합계', '기타법인', '개인', '외국인'] usually
        # But `get_market_investor_net_purchase_by_date` returns columns as investor names.
        
    def analyze_accumulation(self, window=20):
        """
        Analyze net buying accumulation over the last 'window' days.
        """
        # Check available columns
        # pykrx returns '외국인합계', '기관합계'
        needed_cols = ['외국인합계', '기관합계', '외국인'] 
        available_cols = [c for c in needed_cols if c in self.df.columns]
        
        result = {}
        
        for col in available_cols:
            # Calculate cumulative sum over the window
            recent_data = self.df[col].tail(window)
            net_sum = recent_data.sum()
            
            # Check if it's consistently buying (e.g., > 50% of days are positive or Net > 0)
            positive_days = (recent_data > 0).sum()
            
            result[col] = {
                'net_sum': int(net_sum), # Convert numpy.int64 to python int
                'positive_days': int(positive_days),
                'is_accumulating': net_sum > 0 and positive_days >= (window / 2)
            }
            
        return result

    def check_flow_reversal(self, window=5):
        """
        Detect if flow changed recently (e.g., from massive selling to buying).
        """
        # Compare last 5 days vs previous 20 days avg
        # ... logic ...
        return {} # Placeholder
