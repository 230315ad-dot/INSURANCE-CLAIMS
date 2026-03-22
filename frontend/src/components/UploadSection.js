import React, { useState, useRef } from 'react';
import { uploadFile } from '../services/api';

const PILL_CLS = { 'Approved': 'approved', 'Rejected': 'rejected', 'Review Required': 'review' };

export default function UploadSection() {
  const [file, setFile]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult]   = useState(null);
  const [error, setError]     = useState('');
  const ref = useRef();

  const pick = e => {
    const f = e.target.files[0]; if (!f) return;
    const ext = f.name.split('.').pop().toLowerCase();
    if (!['csv','xlsx','xls'].includes(ext)) { setError('Only .csv and .xlsx files supported.'); return; }
    setError(''); setFile(f); setResult(null);
  };

  const upload = async () => {
    setError(''); setLoading(true);
    try {
      const fd = new FormData(); fd.append('file', file);
      const { data } = await uploadFile(fd); setResult(data);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const summary = result
    ? result.predictions.reduce((a, p) => { if (p.decision) a[p.decision] = (a[p.decision] || 0) + 1; return a; }, {})
    : {};

  return (
    <div>
      <div className="section-title">📁 Batch Upload</div>
      <p style={{ fontSize: '0.83rem', color: '#64748b', marginBottom: 16, lineHeight: 1.6 }}>
        Upload CSV or Excel. Required columns: pre_existing, waiting_period_done, icu_multiplier,
        surgery_covered, excluded, claim_amount, policy_type, network_hospital, previous_claims.
      </p>

      {error && <div className="error-alert">{error}</div>}

      <div className={`upload-dropzone${file ? ' active' : ''}`} onClick={() => ref.current.click()}>
        <div className="upload-icon">📂</div>
        <div className="upload-text">
          {file ? `${file.name} (${(file.size / 1024).toFixed(1)} KB)` : 'Click to select CSV or Excel file'}
        </div>
      </div>
      <input ref={ref} type="file" hidden accept=".csv,.xlsx,.xls" onChange={pick} />

      <button className="submit-btn" onClick={upload} disabled={!file || loading} style={{ marginTop: 0 }}>
        {loading ? '⏳ Processing...' : '📤 Upload & Predict'}
      </button>

      {result && (
        <div style={{ marginTop: 20 }}>
          <div className="chip-wrap" style={{ marginBottom: 12 }}>
            <span className="chip">Total: {result.total_rows}</span>
            <span className="chip" style={{ color: '#3b82f6' }}>Processed: {result.processed}</span>
            {Object.entries(summary).map(([d, c]) => (
              <span key={d} className={`pill ${PILL_CLS[d] || ''}`}>{d}: {c}</span>
            ))}
          </div>
          <div className="table-scroll">
            <table className="results-table">
              <thead>
                <tr><th>Row</th><th>Decision</th><th>Probability</th></tr>
              </thead>
              <tbody>
                {result.predictions.map(p => (
                  <tr key={p.row}>
                    <td>{p.row}</td>
                    <td>
                      {p.error
                        ? <span className="pill rejected">Error</span>
                        : <span className={`pill ${PILL_CLS[p.decision] || ''}`}>{p.decision}</span>
                      }
                    </td>
                    <td>{p.probability !== undefined ? `${Math.round(p.probability * 100)}%` : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
