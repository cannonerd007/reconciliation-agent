import React from 'react';
import { Play, RefreshCw, Layers } from 'lucide-react';

export function Header({ onRunDemo, loading, apiOnline }) {
  return (
    <header
      className="panel"
      style={{
        padding: '14px 20px',
        marginBottom: '20px',
        display: 'flex',
        justify: 'space-between',
        alignItems: 'center',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div
          style={{
            width: '32px',
            height: '32px',
            borderRadius: '6px',
            background: 'var(--bg-panel-subtle)',
            border: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Layers style={{ color: 'var(--text-primary)', width: '16px', height: '16px' }} />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <h1 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)', letterSpacing: '-0.01em' }}>
              Reconciliation Pipeline
            </h1>
            <span
              style={{
                fontSize: '0.7rem',
                fontFamily: 'var(--font-mono)',
                padding: '1px 6px',
                borderRadius: '4px',
                background: 'var(--bg-panel-subtle)',
                color: 'var(--text-muted)',
                border: '1px solid var(--border-subtle)',
              }}
            >
              v1.0
            </span>
          </div>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '2px' }}>
            Cross-system deterministic & LLM matching engine
          </p>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        {/* Minimal System Status Pill */}
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            fontSize: '0.75rem',
            fontFamily: 'var(--font-mono)',
            padding: '3px 8px',
            borderRadius: '12px',
            background: 'var(--bg-panel-subtle)',
            border: '1px solid var(--border-subtle)',
            color: 'var(--text-secondary)',
          }}
        >
          <span
            style={{
              width: '6px',
              height: '6px',
              borderRadius: '50%',
              backgroundColor: apiOnline ? '#10b981' : '#f59e0b',
            }}
          />
          <span>{apiOnline ? 'API Connected' : 'Connecting...'}</span>
        </div>

        <button
          className="btn-primary"
          onClick={onRunDemo}
          disabled={loading}
          style={{ opacity: loading ? 0.6 : 1 }}
        >
          {loading ? (
            <RefreshCw style={{ width: '14px', height: '14px', animation: 'spin 1s linear infinite' }} />
          ) : (
            <Play style={{ width: '14px', height: '14px' }} />
          )}
          Run Synthetic Demo
        </button>
      </div>
    </header>
  );
}
