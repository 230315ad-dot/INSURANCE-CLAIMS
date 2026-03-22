"""Bias analysis: approval rate by gender & age group. bias_score = min/max."""
import pandas as pd


def _load_records():
    from .models import ClaimRecord
    qs = ClaimRecord.objects.filter(gender__isnull=False, age_group__isnull=False).values('gender','age_group','decision')
    return pd.DataFrame(list(qs)) if qs.exists() else None


def _synthetic():
    from .train_model import generate_synthetic_data
    from .predict import predict_single
    df = generate_synthetic_data(300)
    df['decision'] = df.apply(lambda r: predict_single(r.to_dict())['decision'], axis=1)
    return df[['gender','age_group','decision']]


def compute_bias() -> dict:
    df = _load_records()
    if df is None or len(df) < 20:
        df = _synthetic()

    df['approved'] = (df['decision'] == 'Approved').astype(int)

    def stats(group_col):
        g = df.groupby(group_col)['approved'].agg(approval_rate='mean', count='count').reset_index()
        rates = g['approval_rate'].values
        score = float(rates.min() / rates.max()) if rates.max() > 0 else 1.0
        return {
            'bias_score': round(score, 4),
            'groups': [{'group': r[group_col], 'approval_rate': round(r['approval_rate'], 4), 'count': int(r['count'])} for _, r in g.iterrows()],
        }

    gender_data = stats('gender')
    age_data    = stats('age_group')

    return {
        'gender':    gender_data,
        'age_group': age_data,
        'interpretation': {
            'gender_fair': gender_data['bias_score'] >= 0.8,
            'age_fair':    age_data['bias_score'] >= 0.8,
            'note': 'Bias score 1.0 = perfectly fair. Below 0.8 = potential bias.',
        },
    }
