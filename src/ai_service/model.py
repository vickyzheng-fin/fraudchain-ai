from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

CATS = {
    "merchant_cat": ["grocery","electronics","luxury","fuel","online","subscription"],
    "channel": ["pos","online","app"],
    "region": ["NA","EU","APAC","LATAM"]
}

def synth(rows=20000, seed=42):
    rng = np.random.default_rng(seed)
    amount = rng.exponential(60, size=rows)
    hour = rng.integers(0, 24, size=rows)
    merchant_cat = rng.choice(CATS["merchant_cat"], size=rows, p=[.25,.15,.05,.2,.25,.1])
    channel = rng.choice(CATS["channel"], size=rows, p=[.55,.35,.10])
    region = rng.choice(CATS["region"], size=rows, p=[.5,.2,.2,.1])
    is_international = (region != "NA").astype(int)
    risk = (0.02*amount + 0.25*(merchant_cat=="luxury") + 0.2*(channel=="online") + 0.25*is_international + 0.08*((hour<6)|(hour>22)))
    p = 1/(1+np.exp(-(risk - 2.2)))
    y = (rng.random(rows) < p).astype(int)
    df = pd.DataFrame({
        "amount": amount, "hour": hour, "is_international": is_international,
        "merchant_cat": merchant_cat, "channel": channel, "region": region,
        "is_fraud": y
    })
    return df

def encode(df: pd.DataFrame):
    df = df.copy()
    for col, cats in CATS.items():
        df[col] = pd.Categorical(df[col], categories=cats)
    X = pd.get_dummies(df.drop(columns=["is_fraud"]), drop_first=False)
    y = df["is_fraud"].astype(int).values
    return X, y

@dataclass
class SimpleFraudModel:
    clf: LogisticRegression
    feature_cols: list[str]
    threshold: float = 0.5
    version: str = "model_v1"

    def predict_proba(self, df: pd.DataFrame) -> float:
        # Expect a single-row dataframe
        X = pd.get_dummies(df, drop_first=False)
        # align columns
        for c in self.feature_cols:
            if c not in X:
                X[c] = 0
        X = X[self.feature_cols]
        proba = float(self.clf.predict_proba(X)[:,1][0])
        return proba

def train_model(seed=0) -> SimpleFraudModel:
    df = synth(rows=25000, seed=seed)
    X, y = encode(df)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(X, y)
    # pick threshold via simple precision-recall heuristic
    proba = clf.predict_proba(X)[:,1]
    thr = np.quantile(proba[y==1], 0.25) # conservative
    return SimpleFraudModel(clf=clf, feature_cols=list(X.columns), threshold=float(thr))
