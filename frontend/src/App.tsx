import { useEffect, useState, type FormEvent } from 'react';
import { Activity, AlertTriangle, ArrowUpRight, CheckCircle2, CircleDollarSign, Database, ShieldCheck, SlidersHorizontal } from 'lucide-react';
import { getDemo, saveTransaction, type Analysis, type DemoRow, type Transaction, type TransactionType } from './api';

import MLMonitor from './components/MLMonitor';
import InferenceLab from './components/InferenceLab';
import Ledger from './components/Ledger';
import LiveMonitor from './components/LiveMonitor';
import AlertCenter from './components/AlertCenter';
import DatasetManager from './components/DatasetManager';
import ModelManager from './components/ModelManager';

const initial: Transaction = {
  amount: 5700, transaction_type: 'TRANSFER', hour_of_day: 2,
  previous_transactions_24h: 12, account_age_days: 30, international: false,
};
const currencies = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 2 });
const types: TransactionType[] = ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN'];

function App() {
  const [revision, setRevision] = useState(0);
  const [savedId, setSavedId] = useState<number | null>(null);
  const [filter, setFilter] = useState('all');
  const [query, setQuery] = useState('');
  const [demoLoading, setDemoLoading] = useState(true);
  const [demoError, setDemoError] = useState('');
  const [rows, setRows] = useState<DemoRow[]>([]);
  const [transaction, setTransaction] = useState<Transaction>(initial);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function refresh() {
    setDemoLoading(true); setDemoError('');
    try { setRows(await getDemo()); } catch (err) { setDemoError((err as Error).message); } finally { setDemoLoading(false); }
  }
  useEffect(() => { void refresh(); }, []);
  const visibleRows = rows.filter(row => (filter === 'all' || row.analysis.risk_level === filter) && row.transaction.transaction_type.toLowerCase().includes(query.toLowerCase().trim()));
  const highCount = rows.filter(row => row.analysis.risk_level === 'high').length;
  const mediumCount = rows.filter(row => row.analysis.risk_level === 'medium').length;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setLoading(true); setError(''); setAnalysis(null); setSavedId(null);
    try { const result = await saveTransaction(transaction); setAnalysis(result.analysis); setSavedId(result.id); setRevision(v => v + 1); }
    catch (err) { setError((err as Error).message); }
    finally { setLoading(false); }
  }
  function numberField(label: string, key: 'amount' | 'hour_of_day' | 'previous_transactions_24h' | 'account_age_days', max?: number) {
    return <label className="field" key={key}><span>{label}</span><input
      aria-label={label} required type="number" min="0" max={max} step={key === 'amount' ? '0.01' : '1'}
      value={transaction[key]} onChange={event => setTransaction(old => ({ ...old, [key]: Number(event.target.value) }))} /></label>;
  }
  return <div className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><ShieldCheck size={23}/></div><div><b>FraudGuard</b><small>RESEARCH PLATFORM</small></div></div>
      <nav aria-label="Main navigation"><a href="#overview"><Activity size={18}/> Overview</a><a href="#simulator"><SlidersHorizontal size={18}/> Risk Simulator</a><a href="#transactions"><Database size={18}/> Demo Transactions</a><a href="#ml-monitor"><Activity size={18}/> AI Monitoring</a><a href="#live"><Activity size={18}/> Live Monitoring</a><a href="#alerts"><AlertTriangle size={18}/> Fraud Alerts</a><a href="#inference"><Activity size={18}/> ML Inference</a><a href="#models"><Activity size={18}/> Models</a><a href="#datasets"><Database size={18}/> Datasets</a><a href="#ledger"><Database size={18}/> Saved Ledger</a></nav>
      <div className="sidebar-foot"><div className="status-dot"/> RESEARCH PLATFORM <p>Separate trained ML and illustrative rule-based paths.</p></div>
    </aside>
    <main id="overview"><a className="skip-link" href="#simulator">Skip to simulator</a>
      <header><div><span className="eyebrow">FINANCIAL RISK INTELLIGENCE</span><h1>Transaction Monitoring</h1><p>Understand suspicious patterns with transparent, reviewable signals.</p></div><span className="environment">RESEARCH DEMO</span></header>
      <section className="stats" aria-label="Sample statistics" aria-busy={demoLoading}>
        <div className="metric"><div className="metric-icon mint"><CircleDollarSign size={20}/></div><span>Sample Transactions</span><strong>{demoLoading || demoError ? "—" : rows.length}</strong><small>Hardcoded synthetic examples</small></div>
        <div className="metric"><div className="metric-icon amber"><AlertTriangle size={20}/></div><span>High Risk Samples</span><strong>{demoLoading || demoError ? "—" : highCount}</strong><small>Illustrative review recommendation</small></div>
        <div className="metric"><div className="metric-icon blue"><Activity size={20}/></div><span>Medium Risk Samples</span><strong>{demoLoading || demoError ? "—" : mediumCount}</strong><small>Demonstration risk scores</small></div>
        <div className="metric"><div className="metric-icon mint"><CheckCircle2 size={20}/></div><span>Model Status</span><strong className="text-status">ML lab</strong><small>Check local artifacts in inference lab</small></div>
      </section>
      <section className="panel distribution" aria-label="Sample risk distribution"><div className="panel-heading"><div><span className="eyebrow">PORTFOLIO SNAPSHOT</span><h2>Risk distribution</h2></div><button className="secondary-button" onClick={() => void refresh()} disabled={demoLoading}>{demoLoading ? 'Loading…' : 'Refresh samples'}</button></div>{demoError ? <p role="alert">{demoError}</p> : demoLoading ? <p role="status">Loading sample data…</p> : rows.length === 0 ? <p>No samples available.</p> : <div className="distribution-grid">{(['low','medium','high'] as const).map(level => { const count = rows.filter(row => row.analysis.risk_level === level).length; return <div key={level}><div className="distribution-label"><span>{level} risk</span><strong>{count} / {rows.length}</strong></div><div className="track"><div className={level} style={{width: (count / rows.length * 100) + '%'}}/></div></div>; })}</div>}</section>
      <section className="content-grid" id="simulator">
        <div className="panel"><div className="panel-heading"><div><span className="eyebrow">LIVE TEST AREA</span><h2>Risk Simulator</h2></div><span className="muted-tag">Rule-based demonstration</span></div>
          <form onSubmit={submit} className="form-grid">
            {numberField('Transaction amount (USD)', 'amount', 1000000000)}
            <label className="field"><span>Transaction type</span><select value={transaction.transaction_type} onChange={event => setTransaction(old => ({ ...old, transaction_type: event.target.value as TransactionType }))}>{types.map(type => <option key={type}>{type}</option>)}</select></label>
            {numberField('Hour of day (0–23)', 'hour_of_day', 23)}
            {numberField('Transactions in past 24h', 'previous_transactions_24h', 100000)}
            {numberField('Account age (days)', 'account_age_days', 100000)}
            <label className="field checkbox-row"><input type="checkbox" checked={transaction.international} onChange={event => setTransaction(old => ({ ...old, international: event.target.checked }))}/> International transfer</label>
            <button type="submit" disabled={loading}>{loading ? 'Analyzing…' : 'Analyze & Save Transaction'}<ArrowUpRight size={17}/></button>
          </form>
        </div>
        <div className="panel result-panel" aria-live="polite" aria-busy={loading}><div className="panel-heading"><div><span className="eyebrow">TRANSPARENT OUTPUT</span><h2>Analysis Result</h2></div></div>
          {!analysis ? <div className="empty-state"><ShieldCheck size={48}/><h3>Ready to analyze</h3><p>Submit a synthetic transaction to view its risk score and contributing signals.</p></div> :
          <div className="analysis">{savedId !== null && <p role="status" className="muted">Saved as transaction #{savedId}</p>}<div className="score-wrap"><div className={`score-ring ${analysis.risk_level}`}><strong>{analysis.risk_score}</strong><span>out of 100</span></div><div><span className={`pill ${analysis.risk_level}`}>{analysis.risk_level.toUpperCase()} RISK</span><p>{analysis.recommended_action.replaceAll('_', ' ')}</p></div></div>
            <h3>Contributing Signals</h3><div className="factor-list">{analysis.factors.length ? analysis.factors.map(factor => <div className="factor" key={factor.code}><span>{factor.description}</span><b>+{factor.points}</b></div>) : <p className="muted">No demonstration rules triggered.</p>}</div><p className="disclaimer">This score is not a fraud probability and does not come from a trained AI model.</p></div>}
        </div>
      </section>
      <section className="panel table-panel" id="transactions"><div className="panel-heading"><div><span className="eyebrow">SYNTHETIC SAMPLE DATA</span><h2>Recent Demonstration Transactions</h2></div><span className="muted-tag">No banking connectivity</span></div><div className="table-tools"><label className="field"><span>Search transaction type</span><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search type…"/></label><label className="field"><span>Risk level</span><select value={filter} onChange={e => setFilter(e.target.value)}><option value="all">All levels</option><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option></select></label></div><div className="table-scroll" tabIndex={0} role="region" aria-label="Sample transactions"><table><thead><tr><th>Type</th><th>Amount</th><th>Hour</th><th>24h Activity</th><th>Risk Score</th><th>Status</th></tr></thead><tbody>{visibleRows.map((row, index) => <tr key={index}><td><strong>{row.transaction.transaction_type}</strong></td><td>{currencies.format(row.transaction.amount)}</td><td>{String(row.transaction.hour_of_day).padStart(2, '0')}:00</td><td>{row.transaction.previous_transactions_24h} transactions</td><td>{row.analysis.risk_score} / 100</td><td><span className={`pill ${row.analysis.risk_level}`}>{row.analysis.risk_level.toUpperCase()}</span></td></tr>)}</tbody></table>{!visibleRows.length && <p className="empty-table" role="status">{demoLoading ? "Loading transactions…" : demoError ? "Unable to load samples." : "No matching transactions."}</p>}</div></section>
      <MLMonitor/>
      <LiveMonitor onSaved={()=>setRevision(v=>v+1)}/>
      <AlertCenter revision={revision}/>
      <Ledger revision={revision}/>
      <DatasetManager/>
      <ModelManager/>
      <InferenceLab/>
      {error && <p className="error" role="alert">{error}. Please ensure the backend server is running.</p>}
      <footer>Financial Fraud Detection & Prevention System · Graduation Research Prototype · No live payment processing</footer>
    </main>
  </div>;
}
export default App;
