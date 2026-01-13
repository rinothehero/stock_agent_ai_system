import sys
import argparse
from datetime import datetime, timedelta
from data.fetcher import DataFetcher
from analysis.technical import TechnicalAnalyzer
from analysis.structure import StructureAnalyzer
from analysis.smart_money import SmartMoneyAnalyzer

def main():
    parser = argparse.ArgumentParser(description='Korean Stock Trend Reversal Analyzer')
    parser.add_argument('ticker', type=str, help='Stock ticker code (e.g., 005930)')
    parser.add_argument('--days', type=int, default=365, help='Analysis period in days')
    
    args = parser.parse_args()
    
    ticker = args.ticker
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=args.days)).strftime("%Y%m%d")
    
    # 1. Fetch Data
    fetcher = DataFetcher()
    name = fetcher.get_stock_name(ticker)
    print(f"\n[Analysis Target] {name} ({ticker})")
    print(f"Period: {start_date} ~ {end_date}")
    
    print("Fetching OHLCV data...")
    ohlcv = fetcher.get_stock_ohlcv(ticker, start_date, end_date)
    if ohlcv.empty:
        print("Failed to fetch OHLCV data.")
        return

    print("Fetching Investor data...")
    investor_df = fetcher.get_investor_trading_trend(ticker, start_date, end_date)

    # 2. Technical Analysis
    tech = TechnicalAnalyzer(ohlcv)
    tech.add_moving_averages()
    tech.add_rsi()
    tech.add_macd()
    
    golden_cross, gc_date = tech.check_golden_cross()
    price_over_200ma = tech.check_price_over_ma(200)
    bullish_divergence = tech.detect_bullish_divergence_rsi()
    
    # 3. Structure Analysis
    struct = StructureAnalyzer(ohlcv)
    trend_structure, trend_date = struct.check_dow_trend_reversal()
    
    # 4. Smart Money Analysis
    smart_money_score = 0
    smart_money_comment = []
    
    if not investor_df.empty:
        sm = SmartMoneyAnalyzer(investor_df)
        accumulation = sm.analyze_accumulation(window=20) # Last month
        
        for entity in accumulation:
            data = accumulation[entity]
            status = "BUYING" if data['is_accumulating'] else "SELLING"
            amount_str = f"{data['net_sum']:,}"
            print(f"[{entity}] 20-day Net: {amount_str} ({status})")
            
            if data['is_accumulating']:
                smart_money_score += 1
                smart_money_comment.append(f"{entity} Accumulating")
    else:
        print("No investor data available.")

    # 5. Output Report
    print("\n" + "="*40)
    print(" TREND REVERSAL REPORT")
    print("="*40)
    
    # Helper to format date
    def fmt_date(d):
        return d.strftime('%Y-%m-%d') if d else "N/A"

    # Check List
    checks = {
        "Dow Structure": f"{trend_structure} (on {fmt_date(trend_date)})",
        "MA Golden Cross (20/60)": f"{'YES' if golden_cross else 'No'} (on {fmt_date(gc_date)})" if golden_cross else "No",
        "Price > 200MA": "YES" if price_over_200ma else "No",
        "RSI Bullish Divergence": "DETECTED" if bullish_divergence else "No",
        "Institutional/Foreign Flow": f"{', '.join(smart_money_comment)}" if smart_money_comment else "Weak"
    }
    
    score = 0
    if "Uptrend" in trend_structure or "Higher" in trend_structure:
        score += 2
    if golden_cross: score += 1
    if price_over_200ma: score += 1
    if bullish_divergence: score += 2
    score += smart_money_score  # +1 for For, +1 for Inst
    
    print(f"Final Score: {score}/7 (Adjusted)")
    print("-" * 30)
    
    for k, v in checks.items():
        print(f" - {k}: {v}")
        
    print("-" * 30)
    if score >= 4:
        print(">> STRONG REVERSAL SIGNAL DETECTED <<")
    elif score >= 2:
        print(">> POTENTIAL REVERSAL / WATCHLIST <<")
    else:
        print(">> WEAK / DOWNTREND CONTINUATION <<")
    print("="*40 + "\n")

if __name__ == "__main__":
    main()
