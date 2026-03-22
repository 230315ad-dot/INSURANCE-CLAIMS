"""Core prediction: feature dict → probability → decision."""
import pandas as pd
from .model_loader import get_model

FEATURE_COLS = [
    'pre_existing','waiting_period_done','icu_multiplier',
    'surgery_covered','excluded','claim_amount',
    'policy_type_basic','policy_type_premium','policy_type_standard',
    'network_hospital','previous_claims',
]


def features_to_df(f: dict) -> pd.DataFrame:
    policy = f.get('policy_type','standard')
    row = {
        'pre_existing':         int(f.get('pre_existing', False)),
        'waiting_period_done':  int(f.get('waiting_period_done', True)),
        'icu_multiplier':       float(f.get('icu_multiplier', 1.0)),
        'surgery_covered':      int(f.get('surgery_covered', False)),
        'excluded':             int(f.get('excluded', False)),
        'claim_amount':         float(f.get('claim_amount', 50000)),
        'policy_type_basic':    int(policy == 'basic'),
        'policy_type_premium':  int(policy == 'premium'),
        'policy_type_standard': int(policy == 'standard'),
        'network_hospital':     int(f.get('network_hospital', True)),
        'previous_claims':      int(f.get('previous_claims', 0)),
    }
    return pd.DataFrame([row])


def make_decision(prob: float) -> str:
    if prob >= 0.7:  return 'Approved'
    if prob <= 0.4:  return 'Rejected'
    return 'Review Required'


def predict_single(features: dict) -> dict:
    model, scaler, _ = get_model()
    df = features_to_df(features)
    prob = float(model.predict_proba(scaler.transform(df))[0][1])
    return {'decision': make_decision(prob), 'probability': round(prob, 4), 'features_df': df}
