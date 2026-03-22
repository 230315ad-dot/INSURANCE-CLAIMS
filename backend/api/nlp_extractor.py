"""Rule-based NLP: converts free text into structured claim features."""
import re

KEYWORDS = {
    'pre_existing':     ['diabetes','hypertension','pre-existing','pre existing','chronic','asthma','heart disease','cancer','thyroid'],
    'icu':              ['icu','intensive care','critical care','ventilator'],
    'surgery':          ['surgery','surgical','operation','bypass','transplant','appendectomy','angioplasty'],
    'excluded':         ['cosmetic','aesthetic','dental','lasik','plastic surgery','elective'],
    'waiting_period':   ['waiting period','completed waiting','policy active','enrolled for'],
    'network_hospital': ['network hospital','empanelled','cashless','approved hospital'],
}

AMOUNT_RE  = re.compile(r'(?:rs\.?|inr|₹|\$)?\s*(\d[\d,]*(?:\.\d+)?)\s*(?:lakh|lac|thousand|k)?', re.I)
CLAIMS_RE  = re.compile(r'(\d+)\s*(?:previous|prior|past)\s*claim', re.I)
POLICY_RE  = re.compile(r'\b(basic|standard|premium)\b', re.I)


def extract_features(text: str) -> dict:
    t = text.lower()

    pre_existing = any(k in t for k in KEYWORDS['pre_existing'])
    icu          = any(k in t for k in KEYWORDS['icu'])
    surgery      = any(k in t for k in KEYWORDS['surgery'])
    excluded     = any(k in t for k in KEYWORDS['excluded'])
    waiting      = any(k in t for k in KEYWORDS['waiting_period'])
    network      = any(k in t for k in KEYWORDS['network_hospital'])

    # Claim amount
    claim_amount = 50000.0
    m = AMOUNT_RE.search(text)
    if m:
        val = float(m.group(1).replace(',', ''))
        if re.search(r'lakh|lac', t):   val *= 100000
        elif re.search(r'thousand|k\b', t): val *= 1000
        claim_amount = val

    # Previous claims
    previous_claims = 0
    cm = CLAIMS_RE.search(text)
    if cm:
        previous_claims = int(cm.group(1))

    # Policy type
    policy_type = 'standard'
    pm = POLICY_RE.search(text)
    if pm:
        policy_type = pm.group(1).lower()

    return {
        'pre_existing':        pre_existing,
        'waiting_period_done': waiting or True,
        'icu_multiplier':      2.0 if icu else 1.0,
        'surgery_covered':     surgery,
        'excluded':            excluded,
        'claim_amount':        claim_amount,
        'policy_type':         policy_type,
        'network_hospital':    network or True,
        'previous_claims':     previous_claims,
    }
