import pandas as pd
import requests
from src.processors.data_preparator import DataPreparator
from src.models.trainer import KayosTrainer

def get_nifty_500_tickers():
    """NSE ki official website se Nifty 500 ki list fetch karne ke liye"""
    print(" [·] Fetching Nifty 500 stock list from NSE Official Source...")
    url = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"
    try:
        
        df = pd.read_csv(url)
        return df['Symbol'].tolist()
    except Exception as e:
        print(f" [!] URL Fetch failed: {e}. Falling back to a manual sample.")
        return ["RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK"]

def main():
    stocks_to_train = get_nifty_500_tickers()
    
    print(f"--- STARTING QUALITY TRAINING ({len(stocks_to_train)} STOCKS) ---")

    preparator = DataPreparator()
    training_df = preparator.prepare_training_data(stocks_to_train, years=3)

    if training_df is None or training_df.empty:
        print(" [!] Error: Data collection failed. Check your internet or Tickers.")
        return

    trainer = KayosTrainer()
    accuracy = trainer.train(training_df)

    print("\n" + "="*50)
    print(f"QUALITY ENGINE READY (NIFTY 500)")
    print(f" Final Accuracy: {accuracy*100:.2f}%")
    print(f" Total Rows: {len(training_df)}")
    print("="*50)

if __name__ == "__main__":
    main()