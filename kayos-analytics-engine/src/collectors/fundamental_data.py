import yfinance as yf
import pandas as pd

class FundamentalCollector:
    def fetch_metrics(self, ticker: str):
        # 1. Clean Ticker (Screener/User input se .NS handle karne ke liye)
        clean_ticker = ticker.split('.')[0]
        symbol = f"{clean_ticker}.NS"
        stock = yf.Ticker(symbol)
        
        try:
            # 2. Fetch Deep Data (Directly from tables)
            # Yeh data .info se zyada accurate hota hai
            bs = stock.balance_sheet
            fin = stock.financials
            info = stock.info

            if bs.empty or fin.empty:
                return self._get_empty_metrics()

            # 3. Manual Calculations for Accuracy
            # Total Debt / Stockholders Equity
            try:
                total_debt = bs.loc['Total Debt'][0]
                equity = bs.loc['Stockholders Equity'][0]
                debt_to_equity = round(total_debt / equity, 2)
            except: debt_to_equity = 0

            # ROCE = EBIT / (Total Assets - Current Liabilities)
            try:
                ebit = fin.loc['Ebit'][0]
                total_assets = bs.loc['Total Assets'][0]
                curr_liab = bs.loc['Total Current Liabilities'][0]
                capital_employed = total_assets - curr_liab
                roce = round((ebit / capital_employed) * 100, 2)
            except: roce = 0

            return {
                "pe_ratio": round(info.get('forwardPE') or info.get('trailingPE') or 0, 2),
                "roce": roce,
                "roe": round(info.get('returnOnEquity', 0) * 100, 2),
                "debt_to_equity": debt_to_equity,
                "promoter_holding": round(info.get('heldPercentInsiders', 0) * 100, 2),
                "pledged_pct": round(info.get('pledgedPercent', 0) * 100, 2),
                "interest_coverage": round(info.get('earningsLow', 0), 2), # Fallback
                "sales_growth_3yr": round(info.get('revenueGrowth', 0) * 100, 2),
                "eps_growth_3yr": round(info.get('earningsGrowth', 0) * 100, 2),
                "sector": info.get('sector', 'Indian Market')
            }

        except Exception as e:
            print(f" [!] Free Data Fetch Error: {e}")
            return self._get_empty_metrics()

    def _get_empty_metrics(self):
        return {k: 0 for k in ["pe_ratio", "roce", "roe", "debt_to_equity", "promoter_holding", 
                               "pledged_pct", "interest_coverage", "sales_growth_3yr", "eps_growth_3yr"]}