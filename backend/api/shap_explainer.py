"""SHAP TreeExplainer — returns top-N feature contributions."""
import shap
import pandas as pd
from .model_loader import get_model
from .train_model import generate_synthetic_data, preprocess, FEATURE_COLS

LABELS = {
    'pre_existing':'Pre-existing Condition','waiting_period_done':'Waiting Period Done',
    'icu_multiplier':'ICU Multiplier','surgery_covered':'Surgery Covered',
    'excluded':'Excluded Procedure','claim_amount':'Claim Amount',
    'policy_type_basic':'Policy: Basic','policy_type_premium':'Policy: Premium',
    'policy_type_standard':'Policy: Standard','network_hospital':'Network Hospital',
    'previous_claims':'Previous Claims',
}

_explainer = None


def _get_explainer():
    global _explainer
    if _explainer: return _explainer
    model, scaler, _ = get_model()
    bg, _ = preprocess(generate_synthetic_data(200))
    _explainer = shap.TreeExplainer(model, data=scaler.transform(bg[:100]), feature_perturbation='interventional')
    return _explainer


def explain(features_df: pd.DataFrame, top_n=5) -> list:
    try:
        model, scaler, _ = get_model()
        sv = _get_explainer().shap_values(scaler.transform(features_df))
        vals = sv[1][0] if isinstance(sv, list) else sv[0]
        results = [
            {'feature': n, 'label': LABELS.get(n, n),
             'shap_value': round(float(v), 4),
             'direction': 'positive' if v > 0 else 'negative',
             'raw_value': float(features_df.iloc[0][n])}
            for n, v in zip(FEATURE_COLS, vals)
        ]
        results.sort(key=lambda x: abs(x['shap_value']), reverse=True)
        return results[:top_n]
    except Exception as e:
        return [{'feature':'error','label':f'Explanation unavailable: {e}','shap_value':0,'direction':'neutral','raw_value':0}]


def generate_explanation(shap_values: list) -> list:
    """
    Convert SHAP feature contributions into human-readable sentences.
    Uses feature name + direction to produce plain-English reasoning.
    """
    explanation = []
    for item in shap_values:
        feature = item['feature']
        value   = item['shap_value']

        if value > 0:
            if 'policy_type_premium' in feature:
                explanation.append('Premium policy provides strong coverage, increasing approval chances.')
            elif 'policy_type_standard' in feature:
                explanation.append('Standard policy provides adequate coverage, supporting approval.')
            elif feature == 'network_hospital':
                explanation.append('Treatment at a network hospital improves approval likelihood.')
            elif feature == 'waiting_period_done':
                explanation.append('Waiting period has been completed, supporting approval.')
            elif feature == 'surgery_covered':
                explanation.append('The required surgery is covered under this policy.')
            elif feature == 'icu_multiplier':
                explanation.append('ICU coverage multiplier is factored in favourably.')
            elif feature == 'claim_amount':
                explanation.append('Claim amount is within an acceptable range for this policy.')
        else:
            if feature == 'pre_existing':
                explanation.append('Presence of a pre-existing condition reduces approval chances.')
            elif feature == 'excluded':
                explanation.append('The procedure may fall under excluded conditions.')
            elif feature == 'previous_claims':
                explanation.append('Multiple previous claims slightly reduce approval probability.')
            elif feature == 'claim_amount':
                explanation.append('High claim amount relative to policy limits reduces approval chances.')
            elif 'policy_type_basic' in feature:
                explanation.append('Basic policy has limited coverage, reducing approval likelihood.')
            elif feature == 'icu_multiplier':
                explanation.append('High ICU cost multiplier increases financial risk, reducing approval.')

    # Always return at least one sentence
    if not explanation:
        explanation.append('Decision based on overall risk profile of the claim.')

    return explanation


def generate_human_explanation(shap_values: list, decision: str) -> list:
    """
    Converts SHAP values + decision into plain-English bullet-point explanation.
    Groups reasons into positive (supporting) and negative (reducing) factors.
    """
    positive = []
    negative = []

    for item in shap_values:
        feature = item['feature']
        value   = item['shap_value']

        if value > 0:
            if feature == 'network_hospital':
                positive.append('treatment in a network hospital improved approval chances')
            elif feature == 'waiting_period_done':
                positive.append('waiting period completion supported the claim')
            elif 'policy_type_premium' in feature:
                positive.append('premium policy coverage contributed positively')
            elif 'policy_type_standard' in feature:
                positive.append('standard policy coverage contributed positively')
            elif feature == 'surgery_covered':
                positive.append('the required surgery is covered under the policy')
            elif feature == 'claim_amount':
                positive.append('claim amount is within acceptable policy limits')
        else:
            if feature == 'excluded':
                negative.append('the procedure is not covered under the policy')
            elif feature == 'pre_existing':
                negative.append('presence of pre-existing conditions reduced approval chances')
            elif feature == 'surgery_covered':
                negative.append('the surgery is not covered under the policy')
            elif feature == 'previous_claims':
                negative.append('multiple previous claims reduced approval probability')
            elif feature == 'claim_amount':
                negative.append('high claim amount relative to policy limits reduced approval chances')
            elif 'policy_type_basic' in feature:
                negative.append('basic policy has limited coverage')

    explanation = []

    if decision == 'Rejected':
        explanation.append('The claim was rejected mainly due to the following reasons:')
        explanation += [f'- {n.capitalize()}.' for n in negative]
        if positive:
            explanation.append('However, some factors slightly supported the claim:')
            explanation += [f'- {p.capitalize()}.' for p in positive]

    elif decision == 'Approved':
        explanation.append('The claim was approved due to these favorable factors:')
        explanation += [f'- {p.capitalize()}.' for p in positive]
        if negative:
            explanation.append('Some factors slightly reduced approval chances:')
            explanation += [f'- {n.capitalize()}.' for n in negative]

    else:  # Review Required
        explanation.append('The claim requires further review due to mixed factors.')
        if positive:
            explanation.append('Factors supporting approval:')
            explanation += [f'- {p.capitalize()}.' for p in positive]
        if negative:
            explanation.append('Factors reducing approval chances:')
            explanation += [f'- {n.capitalize()}.' for n in negative]

    if len(explanation) <= 1:
        explanation.append('- Decision based on overall risk profile of the claim.')

    return explanation
