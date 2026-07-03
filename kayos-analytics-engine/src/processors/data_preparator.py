import yfinance as yf
import pandas as pd
import numpy as np
from src.processors.features import FeatureEngine


class DataPreparator:
    def __init__(self):
        self.feature_engine = FeatureEngine()
        self.feature_names  = FeatureEngine.get_feature_names()

    def prepare_training_data(self, ticker_list, years=3):
        all_data = []

        for ticker in ticker_list:
            print(f" [·] Downloading & Processing: {ticker}")
            stock = yf.Ticker(f"{ticker}.NS")
            df    = stock.history(period=f"{years}y")

            if df.empty:
                print(f" [!] Skipping {ticker} — no data returned")
                continue

            if len(df) < 60:
                print(f" [!] Skipping {ticker} — insufficient rows ({len(df)}), need 60+")
                continue

            df = self.feature_engine.generate_indicators(df)

            missing = [c for c in self.feature_names
                       if c not in df.columns and c != 'Sentiment_Score']
            if missing:
                print(f" [!] Skipping {ticker} — indicators missing: {missing[:3]}...")
                continue

            df['Target_Next_5d'] = df['Close'].shift(-5)
            df['Return_Pct']     = (
                (df['Target_Next_5d'] - df['Close']) / (df['Close'] + 1e-9)
            ) * 100

            df['Label'] = 0
            df.loc[df['Return_Pct'] >  1.5, 'Label'] =  1
            df.loc[df['Return_Pct'] < -1.5, 'Label'] = -1
            df['Sentiment_Score'] = (
                df['Close'].pct_change(5).shift(1).fillna(0).clip(-1, 1)
            )

            required_cols = self.feature_names + ['Label']
            df = df.replace([float('inf'), float('-inf')], np.nan)
            df = df.dropna(subset=required_cols)

            if df.empty:
                print(f" [!] Skipping {ticker} — no rows left after dropna")
                continue

            df['Ticker'] = ticker
            all_data.append(df)

        if not all_data:
            return pd.DataFrame()

        final_df = pd.concat(all_data, ignore_index=True)

        sell = final_df[final_df['Label'] == -1]
        hold = final_df[final_df['Label'] ==  0]
        buy  = final_df[final_df['Label'] ==  1]

        minority_avg = (len(sell) + len(buy)) // 2
        hold_target  = int(minority_avg * 1.2)  

        if len(hold) > hold_target:
            hold = hold.sample(n=hold_target, random_state=42)

        final_df = pd.concat([sell, hold, buy]).sample(frac=1, random_state=42)

        dist  = final_df['Label'].value_counts().sort_index()
        total = len(final_df)
        print(f"\n [✓] Total training rows (after balancing): {total}")
        print(f"     SELL (-1): {dist.get(-1,0):>6}  ({dist.get(-1,0)/total*100:.1f}%)")
        print(f"     HOLD  (0): {dist.get(0, 0):>6}  ({dist.get(0, 0)/total*100:.1f}%)")
        print(f"     BUY  (+1): {dist.get(1, 0):>6}  ({dist.get(1, 0)/total*100:.1f}%)\n")

        return final_df