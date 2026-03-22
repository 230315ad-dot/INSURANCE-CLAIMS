import React, { useState } from 'react';
import { fetchBias } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const COLORS = ['#3b82f6','#06b6d4','#22c55e','#f59e0b'];

function Section({ title, data }) {
  if (!data) return null;
  const { bias_score, groups } = data;
  const fair = bias_score >= 0.8;
  const chartData = groups.map(g => ({ name: g.group, rate: Math.round(g.approval_rate * 100), count: g.count }));

  return (
    <div style={{ marginBottom: 24 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
        <span className="section-title" style={{ margin: 0 }}>{title}</span>
        <span className={fair ? 'bias-score-fair' : 'bias-score-warning'}>
          Score: {bias_score} {fair ? '✅' : '⚠️'}
        </span>
      </div>
      <div className="bias-chart-wrap">
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={chartData} margin={{ top: 4, right: 10, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
            <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 12 }} />
            <YAxis unit="%" domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 11 }} />
            <Tooltip
              contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, color: '#e2e8f0' }}
              formatter={v => `${v}%`}
            />
            <Bar dataKey="rate" name="Approval Rate" radius={[4, 4, 0, 0]}>
              {chartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <div className="chip-wrap">
        {groups.map(g => (
          <span key={g.group} className="chip">
            {g.group}: {Math.round(g.approval_rate * 100)}% (n={g.count})
          </span>
        ))}
      </div>
    </div>
  );
}

export default function BiasPanel() {
  const [data, setData]       = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState('');

  const load = async () => {
    setError(''); setLoading(true);
    try { const { data: r } = await fetchBias(); setData(r); }
    catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  return (
    <div>
      <div className="section-title">⚖️ Bias Analysis</div>
      <p style={{ fontSize: '0.83rem', color: '#64748b', marginBottom: 16, lineHeight: 1.6 }}>
        Measures approval-rate disparities across demographic groups.<br />
        Bias score of 1.0 = perfectly fair. Below 0.8 = potential bias.
      </p>

      {error && <div className="error-alert">{error}</div>}

      {!data && (
        <button className="submit-btn" onClick={load} disabled={loading} style={{ marginTop: 0 }}>
          {loading ? '⏳ Computing...' : '⚖️ Run Bias Analysis'}
        </button>
      )}

      {data && (
        <>
          <Section title="Gender Bias" data={data.gender} />
          <hr className="divider" />
          <Section title="Age Group Bias" data={data.age_group} />
          <hr className="divider" />
          <div style={{
            background: data.interpretation.gender_fair && data.interpretation.age_fair
              ? 'rgba(34,197,94,0.1)' : 'rgba(250,204,21,0.1)',
            border: `1px solid ${data.interpretation.gender_fair && data.interpretation.age_fair ? 'rgba(34,197,94,0.3)' : 'rgba(250,204,21,0.3)'}`,
            borderRadius: 10, padding: '10px 14px',
            fontSize: '0.83rem', color: '#94a3b8',
          }}>
            {data.interpretation.note}
          </div>
          <button className="submit-btn" onClick={load} style={{ marginTop: 12 }}>
            🔄 Refresh
          </button>
        </>
      )}
    </div>
  );
}
