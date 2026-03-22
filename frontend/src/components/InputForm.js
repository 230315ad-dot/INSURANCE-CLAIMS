import React, { useState } from 'react';
import { predictClaim } from '../services/api';

const init = {
  pre_existing: false, waiting_period_done: true, icu_multiplier: 1.0,
  surgery_covered: false, excluded: false, claim_amount: 50000,
  policy_type: 'standard', network_hospital: true, previous_claims: 0,
  gender: '', age_group: '',
};

const TOGGLES = [
  ['pre_existing',        'Pre-existing Condition'],
  ['waiting_period_done', 'Waiting Period Done'],
  ['surgery_covered',     'Surgery Covered'],
  ['excluded',            'Excluded Procedure'],
  ['network_hospital',    'Network Hospital'],
];

export default function InputForm({ onResult }) {
  const [form, setForm]       = useState(init);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState('');

  const set   = k => e => setForm(p => ({ ...p, [k]: e.target.value }));
  const toggl = k => () => setForm(p => ({ ...p, [k]: !p[k] }));

  const submit = async e => {
    e.preventDefault(); setError(''); setLoading(true);
    try {
      const { data } = await predictClaim({
        ...form,
        icu_multiplier:  parseFloat(form.icu_multiplier),
        claim_amount:    parseFloat(form.claim_amount),
        previous_claims: parseInt(form.previous_claims),
      });
      onResult(data);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  return (
    <form onSubmit={submit}>
      <div className="section-title">📋 Structured Claim Input</div>

      {error && <div className="error-alert">{error}</div>}

      {/* Boolean toggles */}
      <div className="toggle-grid">
        {TOGGLES.map(([k, l]) => (
          <div key={k} className="toggle-item" onClick={toggl(k)}>
            <span className="toggle-label">{l}</span>
            <div className={`toggle-switch${form[k] ? ' on' : ''}`} />
          </div>
        ))}
      </div>

      {/* Claim amount + previous claims */}
      <div className="form-grid-2">
        <div className="form-group">
          <label className="form-label">Claim Amount (₹)</label>
          <input className="form-input" type="number" min="0" value={form.claim_amount}
            onChange={set('claim_amount')} required />
        </div>
        <div className="form-group">
          <label className="form-label">Previous Claims</label>
          <input className="form-input" type="number" min="0" max="20" value={form.previous_claims}
            onChange={set('previous_claims')} required />
        </div>
      </div>

      {/* ICU Multiplier slider */}
      <div className="slider-row">
        <div className="slider-label-row">
          <label className="form-label" style={{ margin: 0 }}>ICU Multiplier</label>
          <span className="slider-val">{form.icu_multiplier}x</span>
        </div>
        <input type="range" min="1" max="5" step="0.5" value={form.icu_multiplier}
          onChange={set('icu_multiplier')} />
      </div>

      {/* Policy / Gender / Age */}
      <div className="form-grid-2">
        <div className="form-group">
          <label className="form-label">Policy Type</label>
          <select className="form-select" value={form.policy_type} onChange={set('policy_type')}>
            {['basic','standard','premium'].map(p => (
              <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>
            ))}
          </select>
        </div>
        <div className="form-group">
          <label className="form-label">Gender (optional)</label>
          <select className="form-select" value={form.gender} onChange={set('gender')}>
            <option value="">— Not specified —</option>
            <option value="male">Male</option>
            <option value="female">Female</option>
          </select>
        </div>
        <div className="form-group">
          <label className="form-label">Age Group (optional)</label>
          <select className="form-select" value={form.age_group} onChange={set('age_group')}>
            <option value="">— Not specified —</option>
            {['18-30','31-45','46-60','60+'].map(g => <option key={g} value={g}>{g}</option>)}
          </select>
        </div>
      </div>

      <button type="submit" className="submit-btn" disabled={loading}>
        {loading ? '⏳ Analyzing...' : '🚀 Submit Claim'}
      </button>
    </form>
  );
}
