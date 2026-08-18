import React from 'react';
import { X, Check, AlertOctagon } from 'lucide-react';

export function ExplainabilityDrawer({ result, onClose, onOverride }) {
  if (!result) return null;

  const { explainability, record_a, record_b, confidence_score, status, match_stage, match_id } = result;
  const llm = explainability?.llm_reasoning;

  return (
    <div
      style={{
        position: 'fixed',
        top: 0,
        right: 0,
        bottom: 0,
        width: '500px',
        maxWidth: '90vw',
        background: '#09090b',
        borderLeft: '1px solid var(--border-subtle)',
        boxShadow: '-8px 0 24px rgba(0,0,0,0.6)',
        zIndex: 1000,
        display: 'flex',
        flexDirection: 'column',
        overflowY: 'auto',
      }}
    >
      {/* Drawer Header */}
      <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--bg-panel-subtle)' }}>
        <div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Match ID: {match_id}</div>
          <h2 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)', marginTop: '2px' }}>Explainability & Audit Trace</h2>
        </div>
        <button
          onClick={onClose}
          style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', padding: '4px' }}
        >
          <X style={{ width: '16px', height: '16px' }} />
        </button>
      </div>

      <div style={{ padding: '20px', flex: 1 }}>
        {/* Logic Path Box */}
        <div className="panel-subtle" style={{ padding: '14px', marginBottom: '16px' }}>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px' }}>
            Logic Path Execution
          </div>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--accent-light)', background: 'var(--bg-app)', padding: '6px 10px', borderRadius: '4px', border: '1px solid var(--border-subtle)', marginBottom: '8px' }}>
            {explainability?.logic_path}
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.4 }}>
            {explainability?.summary_text}
          </p>
        </div>

        {/* Confidence & Stage Metrics */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '16px' }}>
          <div className="panel-subtle" style={{ padding: '10px 14px' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Confidence Score</div>
            <div style={{ fontSize: '1.2rem', fontWeight: 600, fontFamily: 'var(--font-mono)', color: confidence_score >= 0.85 ? '#34d399' : '#fbbf24', marginTop: '2px' }}>
              {(confidence_score * 100).toFixed(1)}%
            </div>
          </div>
          <div className="panel-subtle" style={{ padding: '10px 14px' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Pipeline Stage</div>
            <div style={{ fontSize: '0.85rem', fontWeight: 500, color: 'var(--text-primary)', marginTop: '4px', fontFamily: 'var(--font-mono)' }}>
              {match_stage}
            </div>
          </div>
        </div>

        {/* Field Comparisons Matrix */}
        <div style={{ marginBottom: '16px' }}>
          <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '8px' }}>
            Field Level Comparisons
          </div>
          <div className="panel" style={{ overflow: 'hidden' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem' }}>
              <thead>
                <tr style={{ background: 'var(--bg-panel-subtle)', borderBottom: '1px solid var(--border-subtle)', color: 'var(--text-secondary)', textAlign: 'left' }}>
                  <th style={{ padding: '6px 10px' }}>Field (A ➔ B)</th>
                  <th style={{ padding: '6px 10px' }}>Algorithm</th>
                  <th style={{ padding: '6px 10px', textAlign: 'right' }}>Score</th>
                </tr>
              </thead>
              <tbody>
                {explainability?.matched_fields?.map((f, idx) => (
                  <tr key={idx} style={{ borderTop: idx > 0 ? '1px solid var(--border-subtle)' : 'none' }}>
                    <td style={{ padding: '6px 10px', color: 'var(--text-primary)' }}>{f.field_a} ➔ {f.field_b}</td>
                    <td style={{ padding: '6px 10px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{f.match_type}</td>
                    <td style={{ padding: '6px 10px', textAlign: 'right', fontWeight: 600, fontFamily: 'var(--font-mono)', color: f.score >= 0.85 ? '#34d399' : '#fbbf24' }}>
                      {(f.score * 100).toFixed(0)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* LLM Reasoning Block */}
        {llm && (
          <div className="panel-subtle" style={{ padding: '14px', marginBottom: '16px', borderColor: 'rgba(168, 85, 247, 0.3)' }}>
            <div style={{ fontSize: '0.7rem', color: '#c084fc', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px' }}>
              LLM Reasoning Engine · Decision: {llm.decision}
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.4, marginBottom: '8px' }}>
              "{llm.explanation}"
            </p>
            {llm.risk_factors?.length > 0 && (
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                {llm.risk_factors.map((rf, idx) => (
                  <span key={idx} style={{ fontSize: '0.675rem', padding: '1px 6px', background: 'rgba(239, 68, 68, 0.1)', color: '#f87171', borderRadius: '3px', border: '1px solid rgba(239, 68, 68, 0.2)', fontFamily: 'var(--font-mono)' }}>
                    {rf}
                  </span>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Discrepancy Alerts */}
        {explainability?.discrepancies?.length > 0 && (
          <div style={{ marginBottom: '16px' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#fbbf24', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <AlertOctagon style={{ width: '14px', height: '14px' }} />
              Detected Variances ({explainability.discrepancies.length})
            </div>
            {explainability.discrepancies.map((d, idx) => (
              <div key={idx} className="panel-subtle" style={{ padding: '8px 12px', marginBottom: '6px', fontSize: '0.75rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 500, color: 'var(--text-primary)' }}>
                  <span>Variance in '{d.field}'</span>
                  <span style={{ fontSize: '0.675rem', color: '#fbbf24', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>{d.severity}</span>
                </div>
                <div style={{ color: 'var(--text-secondary)', marginTop: '2px', fontFamily: 'var(--font-mono)' }}>
                  A: {String(d.val_a)} | B: {String(d.val_b)}
                </div>
                {d.note && <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '2px' }}>{d.note}</div>}
              </div>
            ))}
          </div>
        )}

        {/* Side-by-side Raw JSON */}
        <div>
          <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '8px' }}>
            Raw Record Comparison
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
            <div className="panel-subtle" style={{ padding: '8px', fontSize: '0.7rem', fontFamily: 'var(--font-mono)' }}>
              <div style={{ color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '4px' }}>Source A</div>
              <pre style={{ margin: 0, whiteSpace: 'pre-wrap', color: 'var(--text-muted)' }}>{JSON.stringify(record_a, null, 2)}</pre>
            </div>
            <div className="panel-subtle" style={{ padding: '8px', fontSize: '0.7rem', fontFamily: 'var(--font-mono)' }}>
              <div style={{ color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '4px' }}>Source B</div>
              <pre style={{ margin: 0, whiteSpace: 'pre-wrap', color: 'var(--text-muted)' }}>{JSON.stringify(record_b, null, 2)}</pre>
            </div>
          </div>
        </div>
      </div>

      {/* Override Action Footer */}
      <div style={{ padding: '12px 20px', borderTop: '1px solid var(--border-subtle)', background: 'var(--bg-panel-subtle)', display: 'flex', gap: '8px', justifyContent: 'flex-end' }}>
        <button
          className="btn-secondary"
          onClick={() => onOverride(match_id, 'REJECTED')}
          style={{ color: '#f87171', borderColor: 'rgba(239, 68, 68, 0.3)' }}
        >
          Reject Match
        </button>
        <button
          className="btn-primary"
          onClick={() => onOverride(match_id, 'APPROVED')}
          style={{ background: '#10b981', borderColor: '#059669' }}
        >
          <Check style={{ width: '13px', height: '13px' }} />
          Approve Match
        </button>
      </div>
    </div>
  );
}
