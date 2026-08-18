import React from 'react';

export function StatsSummary({ summary }) {
  if (!summary) return null;

  const totalMatched = summary.exact_matches + summary.fuzzy_matches + summary.llm_verified_matches;
  const totalMax = Math.max(summary.total_source_a, summary.total_source_b);

  const metrics = [
    {
      label: 'Reconciliation Rate',
      value: `${summary.reconciliation_rate_percent}%`,
      detail: `${totalMatched} of ${totalMax} matched`,
      highlight: true,
    },
    {
      label: 'Exact Matches',
      value: summary.exact_matches,
      detail: 'Deterministic (1.0)',
    },
    {
      label: 'Fuzzy Matches',
      value: summary.fuzzy_matches,
      detail: 'Jaro-Winkler / Amount delta',
    },
    {
      label: 'LLM Verified',
      value: summary.llm_verified_matches,
      detail: 'Semantic reasoning',
    },
    {
      label: 'Flagged Review',
      value: summary.flagged_for_review,
      detail: 'Requires human approval',
    },
    {
      label: 'Unmatched',
      value: summary.unmatched_source_a + summary.unmatched_source_b,
      detail: `${summary.unmatched_source_a} in A · ${summary.unmatched_source_b} in B`,
    },
  ];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: '12px', marginBottom: '20px' }}>
      {metrics.map((m, idx) => (
        <div
          key={idx}
          className="panel"
          style={{
            padding: '12px 16px',
            borderColor: m.highlight ? 'var(--border-muted)' : 'var(--border-subtle)',
          }}
        >
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
            {m.label}
          </div>
          <div
            style={{
              fontSize: '1.4rem',
              fontWeight: 600,
              color: 'var(--text-primary)',
              letterSpacing: '-0.02em',
              marginTop: '4px',
              fontFamily: m.value.toString().includes('%') ? 'var(--font-mono)' : 'inherit',
            }}
          >
            {m.value}
          </div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '2px', fontFamily: 'var(--font-mono)' }}>
            {m.detail}
          </div>
        </div>
      ))}
    </div>
  );
}
