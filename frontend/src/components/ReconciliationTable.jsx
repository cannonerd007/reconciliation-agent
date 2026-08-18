import React, { useState } from 'react';
import { Search, ChevronRight } from 'lucide-react';

export function ReconciliationTable({ results, unmatchedA, unmatchedB, onSelectResult, onOverride }) {
  const [activeTab, setActiveTab] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');

  const filteredResults = results.filter((r) => {
    if (activeTab === 'MATCHED' && r.status !== 'MATCHED') return false;
    if (activeTab === 'FLAGGED' && r.status !== 'FLAGGED_REVIEW') return false;
    if (activeTab === 'EXACT' && r.match_stage !== 'DETERMINISTIC') return false;
    if (activeTab === 'LLM' && r.match_stage !== 'LLM_REASONING') return false;

    if (!searchTerm) return true;
    const term = searchTerm.toLowerCase();
    const strA = JSON.stringify(r.record_a || {}).toLowerCase();
    const strB = JSON.stringify(r.record_b || {}).toLowerCase();
    const trace = (r.explainability?.logic_path || '').toLowerCase();
    return strA.includes(term) || strB.includes(term) || trace.includes(term);
  });

  return (
    <div className="panel" style={{ overflow: 'hidden' }}>
      {/* Table Toolbar */}
      <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
        {/* Filter Tabs */}
        <div style={{ display: 'flex', gap: '4px', background: 'var(--bg-panel-subtle)', padding: '3px', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
          {[
            { id: 'ALL', label: `All (${results.length})` },
            { id: 'MATCHED', label: 'Matched' },
            { id: 'FLAGGED', label: 'Flagged Review' },
            { id: 'EXACT', label: 'Deterministic' },
            { id: 'LLM', label: 'LLM Verified' },
            { id: 'UNMATCHED', label: `Unmatched (${(unmatchedA?.length || 0) + (unmatchedB?.length || 0)})` },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                background: activeTab === tab.id ? 'var(--bg-panel)' : 'transparent',
                color: activeTab === tab.id ? 'var(--text-primary)' : 'var(--text-secondary)',
                border: activeTab === tab.id ? '1px solid var(--border-subtle)' : '1px solid transparent',
                padding: '4px 10px',
                borderRadius: '4px',
                fontSize: '0.75rem',
                fontWeight: 500,
                cursor: 'pointer',
                transition: 'all 0.1s ease',
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Search Input */}
        <div style={{ position: 'relative', width: '220px' }}>
          <Search style={{ position: 'absolute', left: '8px', top: '50%', transform: 'translateY(-50%)', width: '13px', height: '13px', color: 'var(--text-muted)' }} />
          <input
            type="text"
            placeholder="Filter records or rules..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              background: 'var(--bg-panel-subtle)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '4px',
              padding: '4px 8px 4px 28px',
              color: 'var(--text-primary)',
              fontSize: '0.75rem',
              outline: 'none',
              fontFamily: 'var(--font-sans)',
            }}
          />
        </div>
      </div>

      {activeTab === 'UNMATCHED' ? (
        <UnmatchedView unmatchedA={unmatchedA} unmatchedB={unmatchedB} />
      ) : (
        /* Dense Data Table */
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
            <thead>
              <tr style={{ background: 'var(--bg-panel-subtle)', borderBottom: '1px solid var(--border-subtle)', color: 'var(--text-secondary)', textAlign: 'left' }}>
                <th style={{ padding: '8px 12px', fontWeight: 600, fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Stage</th>
                <th style={{ padding: '8px 12px', fontWeight: 600, fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Source A Record</th>
                <th style={{ padding: '8px 12px', fontWeight: 600, fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Source B Record</th>
                <th style={{ padding: '8px 12px', fontWeight: 600, fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.05em', width: '90px' }}>Confidence</th>
                <th style={{ padding: '8px 12px', fontWeight: 600, fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Logic Trace</th>
                <th style={{ padding: '8px 12px', textAlign: 'right', width: '90px' }}></th>
              </tr>
            </thead>
            <tbody>
              {filteredResults.length === 0 ? (
                <tr>
                  <td colSpan={6} style={{ textAlign: 'center', padding: '32px', color: 'var(--text-muted)' }}>
                    No records found matching current criteria.
                  </td>
                </tr>
              ) : (
                filteredResults.map((res) => (
                  <tr
                    key={res.match_id}
                    style={{
                      borderBottom: '1px solid var(--border-subtle)',
                      transition: 'background 0.1s ease',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--bg-panel-subtle)')}
                    onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
                  >
                    <td style={{ padding: '8px 12px' }}>
                      <StageBadge stage={res.match_stage} status={res.status} />
                    </td>

                    <td style={{ padding: '8px 12px' }}>
                      <RecordCell record={res.record_a} />
                    </td>

                    <td style={{ padding: '8px 12px' }}>
                      <RecordCell record={res.record_b} />
                    </td>

                    <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)', fontWeight: 600, color: res.confidence_score >= 0.85 ? '#34d399' : res.confidence_score >= 0.5 ? '#fbbf24' : '#f87171' }}>
                      {(res.confidence_score * 100).toFixed(0)}%
                    </td>

                    <td style={{ padding: '8px 12px' }}>
                      <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>
                        {res.explainability?.logic_path}
                      </div>
                    </td>

                    <td style={{ padding: '8px 12px', textAlign: 'right' }}>
                      <button
                        className="btn-secondary"
                        onClick={() => onSelectResult(res)}
                        style={{ padding: '3px 8px', fontSize: '0.7rem' }}
                      >
                        Inspect
                        <ChevronRight style={{ width: '12px', height: '12px' }} />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

function StageBadge({ stage, status }) {
  if (status === 'FLAGGED_REVIEW') {
    return <span className="badge badge-review">Flagged</span>;
  }
  if (stage === 'DETERMINISTIC') {
    return <span className="badge badge-matched">Exact</span>;
  }
  if (stage === 'FUZZY') {
    return <span className="badge badge-fuzzy">Fuzzy</span>;
  }
  if (stage === 'LLM_REASONING') {
    return <span className="badge badge-llm">LLM</span>;
  }
  return <span className="badge badge-unmatched">Unmatched</span>;
}

function RecordCell({ record }) {
  if (!record) return <span style={{ color: 'var(--text-muted)' }}>—</span>;
  const keys = Object.keys(record);
  const idVal = record.id || record.invoice_id || record.txn_ref || record[keys[0]];
  const nameVal = record.entity_name || record.customer_name || record.vendor || record.payee || record.client || record[keys[1]];
  const amtVal = record.amount ?? record.total_val ?? record.val ?? record[keys[2]];

  return (
    <div>
      <div style={{ fontWeight: 500, color: 'var(--text-primary)', fontSize: '0.8rem' }}>
        {nameVal ? String(nameVal) : 'Record'}
      </div>
      <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'flex', gap: '8px', marginTop: '1px', fontFamily: 'var(--font-mono)' }}>
        <span>{idVal ? String(idVal) : ''}</span>
        {amtVal !== undefined && <span style={{ color: 'var(--text-secondary)' }}>${Number(amtVal).toLocaleString()}</span>}
      </div>
    </div>
  );
}

function UnmatchedView({ unmatchedA, unmatchedB }) {
  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', padding: '16px' }}>
      <div className="panel-subtle" style={{ padding: '12px' }}>
        <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#f87171', marginBottom: '8px' }}>
          Unmatched Records in Source A ({unmatchedA?.length || 0})
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '350px', overflowY: 'auto' }}>
          {unmatchedA?.map((rec, idx) => (
            <div key={idx} style={{ background: 'var(--bg-panel)', padding: '8px', borderRadius: '4px', fontSize: '0.725rem', fontFamily: 'var(--font-mono)', border: '1px solid var(--border-subtle)' }}>
              <pre style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{JSON.stringify(rec, null, 2)}</pre>
            </div>
          ))}
        </div>
      </div>

      <div className="panel-subtle" style={{ padding: '12px' }}>
        <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#f87171', marginBottom: '8px' }}>
          Unmatched Records in Source B ({unmatchedB?.length || 0})
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '350px', overflowY: 'auto' }}>
          {unmatchedB?.map((rec, idx) => (
            <div key={idx} style={{ background: 'var(--bg-panel)', padding: '8px', borderRadius: '4px', fontSize: '0.725rem', fontFamily: 'var(--font-mono)', border: '1px solid var(--border-subtle)' }}>
              <pre style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{JSON.stringify(rec, null, 2)}</pre>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
