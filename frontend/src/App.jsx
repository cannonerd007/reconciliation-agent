import React, { useEffect, useState } from 'react';
import { Header } from './components/Header';
import { StatsSummary } from './components/StatsSummary';
import { FileUploader } from './components/FileUploader';
import { ReconciliationTable } from './components/ReconciliationTable';
import { ExplainabilityDrawer } from './components/ExplainabilityDrawer';
import { checkHealth, runDemoReconciliation, uploadAndReconcile } from './services/api';

export default function App() {
  const [jobData, setJobData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedResult, setSelectedResult] = useState(null);
  const [apiOnline, setApiOnline] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    // Check backend API health
    checkHealth().then((online) => setApiOnline(online));
  }, []);

  const handleRunDemo = async () => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const data = await runDemoReconciliation();
      setJobData(data);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to run synthetic demo.');
    } finally {
      setLoading(false);
    }
  };

  const handleCustomReconcile = async (fileA, fileB, mapping, config) => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const data = await uploadAndReconcile(fileA, fileB, mapping, config);
      setJobData(data);
    } catch (err) {
      setErrorMsg(err.message || 'Reconciliation execution failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleOverride = (matchId, newStatus) => {
    if (!jobData) return;
    const updatedResults = jobData.results.map((r) => {
      if (r.match_id === matchId) {
        return {
          ...r,
          status: newStatus === 'APPROVED' ? 'MATCHED' : 'UNMATCHED',
        };
      }
      return r;
    });
    setJobData({ ...jobData, results: updatedResults });
    setSelectedResult(null);
  };

  return (
    <div style={{ maxWidth: '1280px', margin: '0 auto', padding: '20px 16px' }}>
      <Header onRunDemo={handleRunDemo} loading={loading} apiOnline={apiOnline} />

      {errorMsg && (
        <div className="panel" style={{ borderColor: 'rgba(239, 68, 68, 0.3)', background: 'rgba(239, 68, 68, 0.08)', color: '#f87171', padding: '10px 14px', borderRadius: '6px', marginBottom: '16px', fontSize: '0.8rem' }}>
          {errorMsg}
        </div>
      )}

      <FileUploader onReconcile={handleCustomReconcile} loading={loading} />

      {jobData && (
        <>
          <StatsSummary summary={jobData.summary} />
          <ReconciliationTable
            results={jobData.results}
            unmatchedA={jobData.unmatched_records_a}
            unmatchedB={jobData.unmatched_records_b}
            onSelectResult={(res) => setSelectedResult(res)}
            onOverride={handleOverride}
          />
        </>
      )}

      {!jobData && !loading && (
        <div className="panel-subtle" style={{ padding: '48px 20px', textAlign: 'center', color: 'var(--text-muted)' }}>
          <p style={{ fontSize: '0.875rem', marginBottom: '8px' }}>
            Select Source A and Source B files to begin reconciliation, or run the synthetic dataset.
          </p>
          <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
            Pipeline status: Idle · Waiting for ingestion
          </span>
        </div>
      )}

      <ExplainabilityDrawer
        result={selectedResult}
        onClose={() => setSelectedResult(null)}
        onOverride={handleOverride}
      />
    </div>
  );
}
