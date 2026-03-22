"""
Train XGBoost on synthetic insurance data.
Run once:  py train_model.py
Auto-called by model_loader if no saved model exists.
"""
import os, pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report
from xgboost import XGBClassifier

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR  = os.path.join(BASE_DIR, 'ml_model')
MODEL_PATH = os.path.join(MODEL_DIR, 'xgb_model.pkl')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')
FEATURE_NAMES_PATH = os.path.join(MODEL_DIR, 'feature_names.pkl')

FEATURE_COLS = [
    'pre_existing','waiting_period_done','icu_multiplier',
    'surgery_covered','excluded','claim_amount',
    'policy_type_basic','policy_type_premium','policy_type_standard',
    'network_hospital','previous_claims',
]


def generate_synthetic_data(n=2000):
    np.random.seed(42)
    df = pd.DataFrame({
        'pre_existing':        np.random.randint(0, 2, n),
        'waiting_period_done': np.random.randint(0, 2, n),
        'icu_multiplier':      np.random.choice([1.0,1.5,2.0,3.0], n),
        'surgery_covered':     np.random.randint(0, 2, n),
        'excluded':            np.random.randint(0, 2, n),
        'claim_amount':        np.random.uniform(5000, 500000, n),
        'policy_type':         np.random.choice(['basic','standard','premium'], n),
        'network_hospital':    np.random.randint(0, 2, n),
        'previous_claims':     np.random.randint(0, 6, n),
        'gender':              np.random.choice(['male','female'], n),
        'age_group':           np.random.choice(['18-30','31-45','46-60','60+'], n),
    })

    def label(r):
        s = 0
        if r['waiting_period_done']: s += 2
        if r['network_hospital']:    s += 1
        if r['surgery_covered']:     s += 1
        if not r['pre_existing']:    s += 1
        if not r['excluded']:        s += 2
        if r['claim_amount'] < 100000: s += 1
        if r['previous_claims'] < 2:   s += 1
        if r['policy_type'] == 'premium':  s += 2
        elif r['policy_type'] == 'standard': s += 1
        s += np.random.randint(-1, 2)
        return 1 if s >= 6 else 0

    df['approved'] = df.apply(label, axis=1)
    return df


def preprocess(df):
    df = pd.get_dummies(df, columns=['policy_type'], prefix='policy_type')
    for c in ['policy_type_basic','policy_type_premium','policy_type_standard']:
        if c not in df.columns:
            df[c] = 0
    return df[FEATURE_COLS].astype(float), df['approved']


def train(df=None):
    os.makedirs(MODEL_DIR, exist_ok=True)
    if df is None:
        df = generate_synthetic_data()

    X, y = preprocess(df)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_tr = scaler.fit_transform(X_train)
    X_te = scaler.transform(X_test)

    model = XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        subsample=0.8, colsample_bytree=0.8,
        eval_metric='logloss', random_state=42,
    )
    model.fit(X_tr, y_train, eval_set=[(X_te, y_test)], verbose=False)

    print(classification_report(y_test, model.predict(X_te), target_names=['Rejected','Approved']))

    with open(MODEL_PATH, 'wb') as f: pickle.dump(model, f)
    with open(SCALER_PATH, 'wb') as f: pickle.dump(scaler, f)
    with open(FEATURE_NAMES_PATH, 'wb') as f: pickle.dump(FEATURE_COLS, f)

    print(f"Model saved → {MODEL_PATH}")
    return model, scaler, FEATURE_COLS


if __name__ == '__main__':
    train()
