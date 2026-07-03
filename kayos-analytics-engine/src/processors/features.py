import pandas as pd
import numpy as np


class FeatureEngine:

    # ─── Trend ───────────────────────────────────────────────────────────────

    def calculate_sma(self, series, period):
        return series.rolling(window=period).mean()

    def calculate_ema(self, series, period):
        return series.ewm(span=period, adjust=False).mean()

    # ─── Momentum ────────────────────────────────────────────────────────────

    def calculate_rsi(self, series, period=14):
        delta = series.diff()
        gain  = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss  = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs    = gain / (loss + 1e-9)
        return 100 - (100 / (1 + rs))

    def calculate_stochastic(self, df, k_period=14, d_period=3):
        low_min  = df['Low'].rolling(window=k_period).min()
        high_max = df['High'].rolling(window=k_period).max()
        stoch_k  = 100 * (df['Close'] - low_min) / (high_max - low_min + 1e-9)
        stoch_d  = stoch_k.rolling(window=d_period).mean()
        return stoch_k, stoch_d

    def calculate_williams_r(self, df, period=14):
        high_max = df['High'].rolling(window=period).max()
        low_min  = df['Low'].rolling(window=period).min()
        return -100 * (high_max - df['Close']) / (high_max - low_min + 1e-9)

    def calculate_roc(self, series, period=10):
        return series.pct_change(periods=period) * 100

    def calculate_cci(self, df, period=20):
        tp  = (df['High'] + df['Low'] + df['Close']) / 3
        ma  = tp.rolling(window=period).mean()
        mad = tp.rolling(window=period).apply(
            lambda x: np.mean(np.abs(x - x.mean())), raw=True
        )
        return (tp - ma) / (0.015 * mad + 1e-9)

    # ─── Volatility ───────────────────────────────────────────────────────────

    def calculate_bollinger_bands(self, series, period=20, std_dev=2):
        sma   = series.rolling(window=period).mean()
        std   = series.rolling(window=period).std()
        upper = sma + std_dev * std
        lower = sma - std_dev * std
        width = (upper - lower) / (sma + 1e-9)
        pct_b = (series - lower) / (upper - lower + 1e-9)
        return upper, sma, lower, width, pct_b

    def calculate_atr(self, df, period=14):
        hl  = df['High'] - df['Low']
        hc  = (df['High'] - df['Close'].shift(1)).abs()
        lc  = (df['Low']  - df['Close'].shift(1)).abs()
        tr  = pd.concat([hl, hc, lc], axis=1).max(axis=1)
        return tr.rolling(window=period).mean()

    def calculate_hist_volatility(self, series, period=20):
        log_ret = np.log(series / series.shift(1))
        return log_ret.rolling(window=period).std() * np.sqrt(252)

    # ─── Volume ───────────────────────────────────────────────────────────────

    def calculate_obv_pct_change(self, df, period=20):
        """
        OBV normalized as % change over rolling window.
        Raw cumulative OBV is not comparable across stocks — this is.
        """
        direction = np.sign(df['Close'].diff()).fillna(0)
        obv_raw   = (direction * df['Volume']).cumsum()
        obv_norm  = obv_raw.pct_change(periods=period).fillna(0).clip(-5, 5)
        return obv_norm

    def calculate_vwap(self, df, period=20):
        tp = (df['High'] + df['Low'] + df['Close']) / 3
        return (
            (tp * df['Volume']).rolling(window=period).sum()
            / df['Volume'].rolling(window=period).sum()
        )

    def calculate_ad_pct_change(self, df, period=20):
        """
        A/D Line normalized as % change — same reason as OBV.
        """
        clv    = (
            (df['Close'] - df['Low']) - (df['High'] - df['Close'])
        ) / (df['High'] - df['Low'] + 1e-9)
        ad_raw = (clv * df['Volume']).cumsum()
        return ad_raw.pct_change(periods=period).fillna(0).clip(-5, 5)

    def calculate_cmf(self, df, period=20):
        clv = (
            (df['Close'] - df['Low']) - (df['High'] - df['Close'])
        ) / (df['High'] - df['Low'] + 1e-9)
        return (
            (clv * df['Volume']).rolling(window=period).sum()
            / df['Volume'].rolling(window=period).sum()
        )

    def calculate_force_index(self, df, period=13):
        fi = df['Close'].diff() * df['Volume']
        fi_ema = fi.ewm(span=period, adjust=False).mean()
        # Normalize by rolling std so it's comparable across stocks
        fi_std = fi_ema.rolling(window=50).std()
        return (fi_ema / (fi_std + 1e-9)).clip(-5, 5)

    # ─── Main Generator ───────────────────────────────────────────────────────

    def generate_indicators(self, df):
        """
        Generates all 32 technical indicators.
        All cross-stock cumulative features (OBV, AD_Line, Force_Index)
        are normalized so they're comparable across different tickers.

        Trend     (8): SMA_5, SMA_20, SMA_50, EMA_12, EMA_26,
                       MACD, MACD_Signal, SMA_Cross
        Momentum  (6): RSI, Stoch_K, Stoch_D, Williams_R, ROC_10, CCI
        Volatility(6): BB_Upper, BB_Middle, BB_Lower, BB_Width, ATR, Hist_Volatility
        Volume    (6): OBV, VWAP, AD_Line, CMF, Force_Index, Vol_Force
        Derived   (6): MACD_Hist, RSI_SMA14, Price_vs_SMA20,
                       Price_vs_SMA50, BB_PctB, (Sentiment_Score via DataPreparator)
        """
        if len(df) < 60:
            return df

        # ── Trend (8) ──────────────────────────────────────────────────────
        df['SMA_5']       = self.calculate_sma(df['Close'], 5)
        df['SMA_20']      = self.calculate_sma(df['Close'], 20)
        df['SMA_50']      = self.calculate_sma(df['Close'], 50)
        df['EMA_12']      = self.calculate_ema(df['Close'], 12)
        df['EMA_26']      = self.calculate_ema(df['Close'], 26)
        df['EMA_20']      = self.calculate_ema(df['Close'], 20)   # inference compat
        df['EMA_50']      = self.calculate_ema(df['Close'], 50)   # inference compat
        df['MACD']        = df['EMA_12'] - df['EMA_26']
        df['MACD_Signal'] = self.calculate_ema(df['MACD'], 9)
        df['SMA_Cross']   = (df['SMA_20'] > df['SMA_50']).astype(int)

        # ── Momentum (6) ───────────────────────────────────────────────────
        df['RSI']         = self.calculate_rsi(df['Close'], 14)
        stk, std_d        = self.calculate_stochastic(df)
        df['Stoch_K']     = stk
        df['Stoch_D']     = std_d
        df['Williams_R']  = self.calculate_williams_r(df)
        df['ROC_10']      = self.calculate_roc(df['Close'], 10)
        df['CCI']         = self.calculate_cci(df)

        # ── Volatility (6) ─────────────────────────────────────────────────
        bb_u, bb_m, bb_l, bb_w, bb_pb = self.calculate_bollinger_bands(df['Close'])
        df['BB_Upper']        = bb_u
        df['BB_Middle']       = bb_m
        df['BB_Lower']        = bb_l
        df['BB_Width']        = bb_w
        df['ATR']             = self.calculate_atr(df)
        df['Hist_Volatility'] = self.calculate_hist_volatility(df['Close'])

        # ── Volume (6) — all normalized ────────────────────────────────────
        df['OBV']         = self.calculate_obv_pct_change(df)     # % chg, not raw
        df['VWAP']        = self.calculate_vwap(df)
        df['AD_Line']     = self.calculate_ad_pct_change(df)      # % chg, not raw
        df['CMF']         = self.calculate_cmf(df)
        df['Force_Index'] = self.calculate_force_index(df)        # z-score normalized
        df['Vol_SMA']     = df['Volume'].rolling(window=20).mean()
        df['Vol_Force']   = df['Volume'] / (df['Vol_SMA'] + 1e-9)

        # ── Derived (fills 32nd slot after Sentiment_Score) ────────────────
        df['MACD_Hist']      = df['MACD'] - df['MACD_Signal']
        df['RSI_SMA14']      = df['RSI'].rolling(window=14).mean()
        df['Price_vs_SMA20'] = (df['Close'] - df['SMA_20']) / (df['SMA_20'] + 1e-9)
        df['Price_vs_SMA50'] = (df['Close'] - df['SMA_50']) / (df['SMA_50'] + 1e-9)
        df['BB_PctB']        = bb_pb

        return df

    def get_latest_features(self, df):
        feat_df = self.generate_indicators(df)
        latest  = feat_df.iloc[-1].to_dict()
        return {k: (float(v) if pd.notnull(v) else 0.0) for k, v in latest.items()}

    @staticmethod
    def get_feature_names():
        """32 features used for model training — must stay in sync with trainer.py."""
        return [
            # Trend (8)
            'SMA_5', 'SMA_20', 'SMA_50', 'EMA_12', 'EMA_26',
            'MACD', 'MACD_Signal', 'SMA_Cross',
            # Momentum (6)
            'RSI', 'Stoch_K', 'Stoch_D', 'Williams_R', 'ROC_10', 'CCI',
            # Volatility (6)
            'BB_Upper', 'BB_Middle', 'BB_Lower', 'BB_Width', 'ATR', 'Hist_Volatility',
            # Volume (6)
            'OBV', 'VWAP', 'AD_Line', 'CMF', 'Force_Index', 'Vol_Force',
            # Derived (6)
            'MACD_Hist', 'RSI_SMA14', 'Price_vs_SMA20',
            'Price_vs_SMA50', 'BB_PctB', 'Sentiment_Score',
        ]