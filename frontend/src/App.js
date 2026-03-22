import React, { useState } from 'react';
import './App.css';
import InputForm from './components/InputForm';
import TextInput from './components/TextInput';
import ResultCard from './components/ResultCard';
import BiasPanel from './components/BiasPanel';
import UploadSection from './components/UploadSection';

const TABS = ['📋 Form', '💬 Text / NLP', '📁 Batch Upload', '⚖️ Bias'];

export default function App() {
  const [tab, setTab]       = useState(0);
  const [result, setResult] = useState(null);

  const onResult = data => {
    setResult(data);
    setTimeout(() => document.getElementById('result-panel')?.scrollIntoView({ behavior: 'smooth' }), 100);
  };

  return (
    <div className="app-container">

      {/* ── Header ── */}
      <header className="header">
        <span className="header-icon">🧠</span>
        <div>
          <div className="header-title">Explainable AI Insurance Claims</div>
          <div className="header-sub">XGBoost · SHAP · NLP · Bias Analysis</div>
        </div>
        <div className="header-badges">
          {['XGBoost', 'SHAP', 'NLP', 'PostgreSQL'].map(b => (
            <span key={b} className="badge">{b}</span>
          ))}
        </div>
      </header>

      {/* ── Main Grid ── */}
      <div className="main-grid">

        {/* Left panel — input */}
        <div className="glass-panel">
          <div className="tab-bar">
            {TABS.map((t, i) => (
              <button
                key={i}
                className={`tab-btn${tab === i ? ' active' : ''}`}
                onClick={() => { setTab(i); setResult(null); }}
              >
                {t}
              </button>
            ))}
          </div>

          {tab === 0 && <InputForm onResult={onResult} />}
          {tab === 1 && <TextInput onResult={onResult} />}
          {tab === 2 && <UploadSection />}
          {tab === 3 && <BiasPanel />}
        </div>

        {/* Right panel — result */}
        <div className="glass-panel" id="result-panel">
          {result ? (
            <ResultCard result={result} />
          ) : (
            <div className="empty-state">
              <div className="empty-icon">🏥</div>
              <div className="empty-title">Submit a claim to see the AI decision</div>
              <div className="empty-sub">Results include decision, confidence score,<br/>SHAP explanation and human-readable reasoning</div>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
