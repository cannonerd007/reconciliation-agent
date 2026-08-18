import React, { useState } from 'react';
import { Upload, FileText, SlidersHorizontal, ArrowRight } from 'lucide-react';

export function FileUploader({ onReconcile, loading }) {
  const [fileA, setFileA] = useState(null);
  const [fileB, setFileB] = useState(null);
  const [showConfig, setShowConfig] = useState(false);
  const [fuzzyThreshold, setFuzzyThreshold] = useState(0.85);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!fileA || !fileB) return;
    onReconcile(fileA, fileB, null, { fuzzy_threshold: parseFloat(fuzzyThreshold) });
  };

  return (
    <div className="panel" style={{ padding: '20px', marginBottom: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
        <div style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Upload style={{ width: '15px', height: '15px', color: 'var(--text-secondary)' }} />
          Ingest Data Sources
        </div>
        <button
          type="button"
          className="btn-secondary"
          onClick={() => setShowConfig(!showConfig)}
          style={{ padding: '4px 10px', fontSize: '0.75rem' }}
        >
          <SlidersHorizontal style={{ width: '13px', height: '13px' }} />
          {showConfig ? 'Hide Config' : 'Matching Config'}
        </button>
      </div>

      {showConfig && (
        <div className="panel-subtle" style={{ padding: '14px', marginBottom: '16px', display: 'flex', gap: '20px', alignItems: 'center' }}>
          <div>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '4px', fontFamily: 'var(--font-mono)' }}>
              Fuzzy Match Auto-Accept Threshold: <strong>{fuzzyThreshold}</strong>
            </label>
            <input
              type="range"
              min="0.60"
              max="0.95"
              step="0.05"
              value={fuzzyThreshold}
              onChange={(e) => setFuzzyThreshold(e.target.value)}
              style={{ width: '180px', accentColor: 'var(--accent-primary)' }}
            />
          </div>
          <span style={{ fontSize: '0.725rem', color: 'var(--text-muted)' }}>
            Unresolved record pairs scoring between 0.50 and {fuzzyThreshold} auto-route to Stage 3 LLM Reasoning.
          </span>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 32px 1fr', gap: '12px', alignItems: 'center' }}>
          {/* File A Panel */}
          <div
            className="panel-subtle"
            style={{
              padding: '16px',
              textAlign: 'center',
              borderStyle: fileA ? 'solid' : 'dashed',
              borderColor: fileA ? 'var(--border-focus)' : 'var(--border-subtle)',
              cursor: 'pointer',
              transition: 'border-color 0.15s ease',
            }}
          >
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              id="file-a-input"
              style={{ display: 'none' }}
              onChange={(e) => setFileA(e.target.files[0])}
            />
            <label htmlFor="file-a-input" style={{ cursor: 'pointer', display: 'block' }}>
              <FileText style={{ width: '22px', height: '22px', color: fileA ? 'var(--accent-light)' : 'var(--text-muted)', marginBottom: '6px' }} />
              <div style={{ fontSize: '0.825rem', fontWeight: 500, color: 'var(--text-primary)' }}>
                {fileA ? fileA.name : 'Source A (e.g. CRM / Invoices)'}
              </div>
              <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', marginTop: '2px', fontFamily: 'var(--font-mono)' }}>
                {fileA ? `${(fileA.size / 1024).toFixed(1)} KB` : 'CSV or Excel (.xlsx)'}
              </div>
            </label>
          </div>

          <div style={{ display: 'flex', justifyContent: 'center' }}>
            <ArrowRight style={{ color: 'var(--text-muted)', width: '16px', height: '16px' }} />
          </div>

          {/* File B Panel */}
          <div
            className="panel-subtle"
            style={{
              padding: '16px',
              textAlign: 'center',
              borderStyle: fileB ? 'solid' : 'dashed',
              borderColor: fileB ? 'var(--border-focus)' : 'var(--border-subtle)',
              cursor: 'pointer',
              transition: 'border-color 0.15s ease',
            }}
          >
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              id="file-b-input"
              style={{ display: 'none' }}
              onChange={(e) => setFileB(e.target.files[0])}
            />
            <label htmlFor="file-b-input" style={{ cursor: 'pointer', display: 'block' }}>
              <FileText style={{ width: '22px', height: '22px', color: fileB ? 'var(--accent-light)' : 'var(--text-muted)', marginBottom: '6px' }} />
              <div style={{ fontSize: '0.825rem', fontWeight: 500, color: 'var(--text-primary)' }}>
                {fileB ? fileB.name : 'Source B (e.g. ERP / Payments)'}
              </div>
              <div style={{ fontSize: '0.725rem', color: 'var(--text-muted)', marginTop: '2px', fontFamily: 'var(--font-mono)' }}>
                {fileB ? `${(fileB.size / 1024).toFixed(1)} KB` : 'CSV or Excel (.xlsx)'}
              </div>
            </label>
          </div>
        </div>

        <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '14px' }}>
          <button
            type="submit"
            className="btn-primary"
            disabled={!fileA || !fileB || loading}
            style={{ opacity: (!fileA || !fileB || loading) ? 0.5 : 1 }}
          >
            {loading ? 'Executing Pipeline...' : 'Run Pipeline'}
          </button>
        </div>
      </form>
    </div>
  );
}
