import { useEffect, useState } from 'react';
import { fetchHealthCheck, fetchLatestReport } from './api/reportClient';
import type { MarketResearchReport } from './types/marketResearch';

function App() {
  const [isOnline, setIsOnline] = useState<boolean>(false);
  const [report, setReport] = useState<MarketResearchReport | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [showJson, setShowJson] = useState<boolean>(false);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      setError(null);
      const online = await fetchHealthCheck();
      setIsOnline(online);
      
      if (online) {
        try {
          const data = await fetchLatestReport();
          setReport(data);
        } catch (err: any) {
          setError(err.message || 'Failed to load report');
        }
      } else {
        setError('Backend is offline. Please start the FastAPI server on port 8000.');
      }
      setLoading(false);
    }
    
    loadData();
  }, []);

  const getStatusClass = (text: string) => {
    if (!text) return '';
    const upper = text.toUpperCase();
    if (upper.includes('NO_TRADE') || upper.includes('BLOCKED')) return 'flag-danger';
    if (upper.includes('REDUCE_SIZE') || upper.includes('CAUTION')) return 'flag-warning';
    if (upper.includes('WAIT')) return 'flag-neutral';
    if (upper.includes('ALLOWED') || upper.includes('BUY') || upper.includes('SELL')) return 'flag-safe';
    return '';
  };

  if (loading) {
    return <div className="dashboard-container"><div className="glass-panel">Loading Market Data...</div></div>;
  }

  return (
    <div className="dashboard-container">
      <header className="header">
        <div>
          <h1 style={{margin: 0}}>Market Research Dashboard</h1>
          <p style={{margin: '0.5rem 0 0 0', color: 'var(--text-secondary)'}}>Read-only Advisory View</p>
        </div>
        <div className={`status-badge ${isOnline ? 'status-online' : 'status-offline'}`}>
          {isOnline ? 'API Connected' : 'API Offline'}
        </div>
      </header>

      {error && (
        <div className="glass-panel" style={{borderColor: 'var(--danger)'}}>
          <h3 className="flag-danger" style={{marginTop: 0}}>Connection Error</h3>
          <p>{error}</p>
        </div>
      )}

      {report && (
        <>
          <div className="glass-panel">
            <h2>Macro Context</h2>
            <div className="grid-3" style={{marginBottom: '1rem'}}>
              <div className="metric-box">
                <div className="metric-label">Session</div>
                <div className="metric-value">{report.session}</div>
              </div>
              <div className="metric-box">
                <div className="metric-label">Timestamp</div>
                <div className="metric-value">{new Date(report.timestamp).toLocaleString()}</div>
              </div>
              <div className="metric-box">
                <div className="metric-label">Risk Level</div>
                <div className={`metric-value ${getStatusClass(report.macro_context?.risk_level)}`}>
                  {report.macro_context?.risk_level || 'N/A'}
                </div>
              </div>
            </div>
            <div className="metric-box">
              <div className="metric-label">Summary</div>
              <div>{report.macro_context?.summary || 'No summary available.'}</div>
            </div>
          </div>

          <h2>Symbol Decisions</h2>
          {report.decisions?.map((dec, idx) => (
            <div key={idx} className="glass-panel symbol-card">
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem'}}>
                <h3 style={{margin: 0, fontSize: '1.5rem'}}>{dec.symbol}</h3>
                <div className={`metric-value ${getStatusClass(dec.final_decision)}`}>
                  {dec.final_decision}
                </div>
              </div>
              
              <div className="grid-4" style={{marginBottom: '1rem'}}>
                <div className="metric-box">
                  <div className="metric-label">Macro Bias</div>
                  <div className={getStatusClass(dec.macro_bias)}>{dec.macro_bias}</div>
                </div>
                <div className="metric-box">
                  <div className="metric-label">W1 Bias</div>
                  <div className={getStatusClass(dec.w1_bias)}>{dec.w1_bias}</div>
                </div>
                <div className="metric-box">
                  <div className="metric-label">D1 Bias</div>
                  <div className={getStatusClass(dec.d1_bias)}>{dec.d1_bias}</div>
                </div>
                <div className="metric-box">
                  <div className="metric-label">Score</div>
                  <div className="metric-value">{dec.confidence_score}/100</div>
                </div>
              </div>

              <div className="grid-3" style={{marginBottom: '1rem'}}>
                <div className="metric-box">
                  <div className="metric-label">Bot V9 Permission</div>
                  <div className={getStatusClass(dec.bot_v9_permission)}>{dec.bot_v9_permission}</div>
                </div>
                <div className="metric-box">
                  <div className="metric-label">Risk Mode</div>
                  <div className={getStatusClass(dec.risk_mode)}>{dec.risk_mode}</div>
                </div>
                <div className="metric-box">
                  <div className="metric-label">DCA Permission</div>
                  <div>{dec.dca_permission}</div>
                </div>
              </div>

              {dec.no_trade_if && dec.no_trade_if.length > 0 && (
                <div style={{marginTop: '1rem'}}>
                  <div className="metric-label" style={{color: 'var(--danger)'}}>Risk Blocks / No Trade If:</div>
                  <div>
                    {dec.no_trade_if.map((reason, i) => (
                      <span key={i} className="reason-tag">{reason}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}

          <button 
            className="collapse-btn" 
            onClick={() => setShowJson(!showJson)}
          >
            {showJson ? 'Hide Raw JSON' : 'Show Raw JSON'}
          </button>

          {showJson && (
            <div className="raw-json" style={{marginTop: '1rem'}}>
              <pre>{JSON.stringify(report, null, 2)}</pre>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default App;
