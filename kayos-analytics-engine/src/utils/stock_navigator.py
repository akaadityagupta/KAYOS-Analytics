from nsepython import nse_quote_meta, nse_eq_symbols
import yfinance as yf
from datetime import datetime

class StockNavigator:
    def __init__(self):
        self.master_list = []

    def load_listed_stocks(self):
        try:
            self.master_list = nse_eq_symbols()
            return self.master_list
        except:
            self.master_list = ["TCS", "RELIANCE", "INFY", "HDFCBANK"]
            return self.master_list

            
    def search_stocks(self, query, limit=10):
        
        if not query or len(query) < 1:
            return []
        
        query = query.upper().strip()
        
        starts_with = [s for s in self.master_list if s.startswith(query)]
   
        contains = [s for s in self.master_list if query in s and not s.startswith(query)]
        
        results = starts_with + contains
        return results[:limit]


    def get_stock_live_status(self, ticker):
        """Official NSE fetch with YFinance Fallback"""
        try:
    
            meta = nse_quote_meta(ticker)
          
            if meta and 'priceInfo' in meta:
                price_info = meta.get('priceInfo', {})
                metadata = meta.get('metadata', {})
                return {
                    "ltp": price_info.get('lastPrice', 0),
                    "change_percent": round(price_info.get('pChange', 0), 2),
                    "high": price_info.get('intraDayHighLow', {}).get('max', 0),
                    "low": price_info.get('intraDayHighLow', {}).get('min', 0),
                    "open": price_info.get('open', 0),
                    "prev_close": price_info.get('previousClose', 0),
                    "timestamp": metadata.get('lastUpdateTime', datetime.now().strftime("%H:%M:%S")),
                    "status": "NSE_LIVE"
                }
        except Exception as e:
            pass 

        try:
            yticker = f"{ticker}.NS"
            stock = yf.Ticker(yticker)
            fast = stock.fast_info
            
            return {
                "ltp": round(fast.last_price, 2),
                "change_percent": round(((fast.last_price - fast.previous_close)/fast.previous_close)*100, 2),
                "high": round(fast.day_high, 2),
                "low": round(fast.day_low, 2),
                "open": round(fast.open, 2),
                "prev_close": round(fast.previous_close, 2),
                "timestamp": datetime.now().strftime("%H:%M:%S") + " (YF)",
                "status": "YF_BACKUP"
            }
        except:
            return {"ltp": 0, "change_percent": 0, "high": 0, "low": 0, "status": "Offline"}