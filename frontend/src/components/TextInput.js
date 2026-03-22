import React, { useState } from 'react';
import { predictText } from '../services/api';

export default function TextInput({ onResult }) {
  const [text, setText]       = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState('');

  const submit = async e => {
    e.preventDefault(); setError(''); setLoading(true);
    try {
      const { data } = await predictText(text);
      onResult(data);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  return (
    <form onSubmit={submit}>
      <div className="section-title">💬 Natural Language Claim</div>
      <p style={{ fontSize: '0.83rem', color: '#64748b', marginBottom: '16px', lineHeight: 1.6 }}>
        Describe the claim in plain English — the NLP engine extracts features automatically.
      </p>

      {error && <div className="error-alert">{error}</div>}

      <div className="form-group">
        <label className="form-label">Claim Description</label>
        <textarea
          className="form-textarea"
          placeholder={`Example: "Patient has diabetes and hypertension. Admitted to ICU for cardiac surgery at a network hospital. Claim Rs. 2,50,000. Premium policy, waiting period completed. No previous claims."`}
          value={text}
          onChange={e => setText(e.target.value)}
          required
        />
      </div>

      <button type="submit" className="submit-btn" disabled={loading || !text.trim()}>
        {loading ? '⏳ Extracting & Analyzing...' : '🔍 Analyze Text'}
      </button>
    </form>
  );
}
