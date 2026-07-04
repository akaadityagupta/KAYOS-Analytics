import yfinance as yf
from src.processors.features import FeatureEngine

class MarketDataCollector:
    def __init__(self):
        self.feature_engine = FeatureEngine()

    def fetch_basic_metrics(self, ticker: str):
        # We need at least 60 days to calculate a 50-day EMA
        stock = yf.Ticker(f"{ticker}.NS")
        df = stock.history(period="60d")
        
        if df.empty:
            return None

        # Generate custom features using your FeatureEngine
        features = self.feature_engine.get_latest_features(df)
        
        # Ensure ALL keys used in main.py are present here
        return {
            "symbol": ticker,
            "ltp": round(features['Close'], 2),
            "rsi": round(features['RSI'], 2),
            "macd": round(features['MACD'], 4),
            "ema_20": round(features['EMA_20'], 2),
            "ema_50": round(features['EMA_50'], 2),  # This was missing!
            "trend": "Bullish" if features['EMA_20'] > features['EMA_50'] else "Bearish"
        }