import React from 'react';

const KEY = {
  'Approved':        { cls: 'approved', emoji: '✅' },
  'Rejected':        { cls: 'rejected', emoji: '❌' },
  'Review Required': { cls: 'review',   emoji: '⚠️' },
};

function ShapBar({ item }) {
  const pct   = Math.min(Math.abs(item.shap_value) / 0.5 * 100, 100);
  const isPos = item.direction === 'positive';
  return (
    <div className="shap-row">
      <div className="shap-label-row">
        <span className="shap-label" title={`${item.feature} = ${item.raw_value}`}>{item.label}</span>
        <span className={isPos ? 'shap-val-pos' : 'shap-val-neg'}>
          {isPos ? '+' : ''}{item.shap_value}
        </span>
      </div>
      <div className="shap-track">
        {isPos
          ? <div className="shap-fill-pos" style={{ width: `${pct / 2}%` }} />
          : <div className="shap-fill-neg" style={{ width: `${pct / 2}%`, right: '50%', left: 'auto' }} />
        }
        <div className="shap-center" />
      </div>
    </div>
  );
}

export default function ResultCard({ result }) {
  if (!result) return null;

  const { decision, probability, shap, human_explanation, explanation, extracted_features } = result;
  const cfg = KEY[decision] || KEY['Review Required'];
  const pct = (probability * 100).toFixed(2);

  // Support both old (explanation=objects) and new (shap=objects) format
  const shapData     = shap || (Array.isArray(explanation) && explanation[0]?.shap_value !== undefined ? explanation : []);
  const humanLines   = Array.isArray(human_explanation) ? human_explanation : [];

  return (
    <div className="result-card">

      {/* Decision + confidence */}
      <div className="decision-header">
        <div className={`decision-title ${cfg.cls}`}>{cfg.emoji} {decision}</div>
        <div className={`confidence-badge ${cfg.cls}`}>{pct}% confidence</div>
      </div>

      {/* Progress bar */}
      <div className="progress-wrap">
        <div className="progress-bar">
          <div className={`progress-bar-fill ${cfg.cls}`} style={{ width: `${pct}%` }} />
        </div>
        <div className="progress-labels">
          <span>0% — Reject</span>
          <span>100% — Approve</span>
        </div>
      </div>

      {/* Human explanation */}
      {humanLines.length > 0 && (
        <>
          <hr className="divider" />
          <div className="section-title">🧠 Explanation in Simple Terms</div>
          <div className="explanation-box human-explanation">
            {humanLines.map((line, i) => {
              const isHeader = !line.startsWith('-');
              return (
                <p key={i} className={isHeader ? 'explanation-header' : 'explanation-bullet'}
                  style={{ marginBottom: isHeader && i > 0 ? '8px' : '2px', marginTop: isHeader && i > 0 ? '12px' : 0 }}>
                  {line}
                </p>
              );
            })}
          </div>
        </>
      )}

      {/* SHAP bars */}
      {shapData.length > 0 && (
        <>
          <hr className="divider" />
          <div className="section-title">📊 Top Influencing Factors (SHAP)</div>
          {shapData.map((item, i) => <ShapBar key={i} item={item} />)}
        </>
      )}

      {/* NLP extracted features */}
      {extracted_features && (
        <>
          <hr className="divider" />
          <div className="section-title">🔍 NLP Extracted Features</div>
          <div className="chip-wrap">
            {Object.entries(extracted_features).map(([k, v]) => (
              <span key={k} className="chip">{k.replace(/_/g, ' ')}: {String(v)}</span>
            ))}
          </div>
        </>
      )}

    </div>
  );
}
