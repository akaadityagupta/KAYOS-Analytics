import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from src.processors.features import FeatureEngine
import joblib
import os


class KayosTrainer:
    def __init__(self):
        self.feature_names = FeatureEngine.get_feature_names()
        self.model = RandomForestClassifier(
            n_estimators=500,
            max_depth=14,           
            min_samples_leaf=15,
            min_samples_split=30,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1,
            class_weight='balanced' 
        )
        self.model_path = "data/kayos_rf_model.pkl"

    def train(self, df):
        df = df.replace([float('inf'), float('-inf')], 0)
        df = df.dropna(subset=self.feature_names + ['Label'])

        X = df[self.feature_names]
        y = df['Label']

        # Temporal split — preserves time order
        split_idx = int(len(df) * 0.8)
        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

        print(f" [·] Training Random Forest on {len(X_train)} samples | Features: {len(self.feature_names)}")
        self.model.fit(X_train, y_train)

        predictions = self.model.predict(X_test)
        acc = accuracy_score(y_test, predictions)

        print(f" [✓] Training Complete. Accuracy: {acc * 100:.2f}%")
        print("\nClassification Report:\n", classification_report(y_test, predictions))

        importances = sorted(
            zip(self.feature_names, self.model.feature_importances_),
            key=lambda x: x[1], reverse=True
        )
        print("\n Top-10 Feature Importances:")
        for name, imp in importances[:10]:
            print(f"   {name:<22} {imp:.4f}")

        os.makedirs('data', exist_ok=True)
        joblib.dump(self.model, self.model_path)
        print(f"\n [!] Model saved at: {self.model_path}")

        return acc