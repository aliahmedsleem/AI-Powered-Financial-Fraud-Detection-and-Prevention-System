import { useEffect, useState, type FormEvent } from 'react';
import { Activity, AlertTriangle, ArrowUpRight, CheckCircle2, CircleDollarSign, Database, ShieldCheck, SlidersHorizontal } from 'lucide-react';
import { getDemo, scoreTransaction, type Analysis, type DemoRow, type Transaction, type TransactionType } from './api';

const initial: Transaction = {
  amount: 5700, transaction_type: 'TRANSFER', hour_of_day: 2,
  previous_transactions_24h: 12, account_age_days: 30, international: false,
};
const currencies = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 2 });
const types: TransactionType[] = ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN'];

function App() {
  const [rows, setRows] = useState<DemoRow[]>([]);
  const [transaction, setTransaction] = useState<Transaction>(initial);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => { getDemo().then(setRows).catch((err: Error) => setError(err.message)); }, []);
  const highCount = rows.filter(row => row.analysis.risk_level === 'high').length;
  const mediumCount = rows.filter(row => row.analysis.risk_level === 'medium').length;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setLoading(true); setError('');
    try { setAnalysis(await scoreTransaction(transaction)); }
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
      <nav><span className="nav-active"><Activity size={18}/> Overview</span><span><SlidersHorizontal size={18}/> Risk Simulator</span><span><Database size={18}/> Demo Transactions</span></nav>
      <div className="sidebar-foot"><div className="status-dot"/> FOUNDATION PHASE <p>Illustrative rule-based scoring only. No ML models trained.</p></div>
    </aside>
    <main>
      <header><div><span className="eyebrow">FINANCIAL RISK INTELLIGENCE</span><h1>Transaction Monitoring</h1><p>Understand suspicious patterns with transparent, reviewable signals.</p></div><span className="environment">RESEARCH DEMO</span></header>
      <section className="stats">
        <div className="metric"><div className="metric-icon mint"><CircleDollarSign size={20}/></div><span>Sample Transactions</span><strong>{rows.length}</strong><small>Hardcoded synthetic examples</small></div>
        <div className="metric"><div className="metric-icon amber"><AlertTriangle size={20}/></div><span>High Risk Samples</span><strong>{highCount}</strong><small>Illustrative review recommendation</small></div>
        <div className="metric"><div className="metric-icon blue"><Activity size={20}/></div><span>Medium Risk Samples</span><strong>{mediumCount}</strong><small>Demonstration risk scores</small></div>
        <div className="metric"><div className="metric-icon mint"><CheckCircle2 size={20}/></div><span>Model Status</span><strong className="text-status">Not trained</strong><small>ML pipeline is a future phase</small></div>
      </section>
      <section className="content-grid">
        <div className="panel"><div className="panel-heading"><div><span className="eyebrow">LIVE TEST AREA</span><h2>Risk Simulator</h2></div><span className="muted-tag">Rule-based demonstration</span></div>
          <form onSubmit={submit} className="form-grid">
            {numberField('Transaction amount (USD)', 'amount', 1000000000)}
            <label className="field"><span>Transaction type</span><select value={transaction.transaction_type} onChange={event => setTransaction(old => ({ ...old, transaction_type: event.target.value as TransactionType }))}>{types.map(type => <option key={type}>{type}</option>)}</select></label>
            {numberField('Hour of day (0–23)', 'hour_of_day', 23)}
            {numberField('Transactions in past 24h', 'previous_transactions_24h', 100000)}
            {numberField('Account age (days)', 'account_age_days', 100000)}
            <label className="field checkbox-row"><input type="checkbox" checked={transaction.international} onChange={event => setTransaction(old => ({ ...old, international: event.target.checked }))}/> International transfer</label>
            <button type="submit" disabled={loading}>{loading ? 'Analyzing…' : 'Analyze Transaction'}<ArrowUpRight size={17}/></button>
          </form>
        </div>
        <div className="panel result-panel"><div className="panel-heading"><div><span className="eyebrow">TRANSPARENT OUTPUT</span><h2>Analysis Result</h2></div></div>
          {!analysis ? <div className="empty-state"><ShieldCheck size={48}/><h3>Ready to analyze</h3><p>Submit a synthetic transaction to view its risk score and contributing signals.</p></div> :
          <div className="analysis"><div className="score-wrap"><div className={`score-ring ${analysis.risk_level}`}><strong>{analysis.risk_score}</strong><span>out of 100</span></div><div><span className={`pill ${analysis.risk_level}`}>{analysis.risk_level.toUpperCase()} RISK</span><p>{analysis.recommended_action.replaceAll('_', ' ')}</p></div></div>
            <h3>Contributing Signals</h3><div className="factor-list">{analysis.factors.length ? analysis.factors.map(factor => <div className="factor" key={factor.code}><span>{factor.description}</span><b>+{factor.points}</b></div>) : <p className="muted">No demonstration rules triggered.</p>}</div><p className="disclaimer">This score is not a fraud probability and does not come from a trained AI model.</p></div>}
        </div>
      </section>
      <section className="panel table-panel"><div className="panel-heading"><div><span className="eyebrow">SYNTHETIC SAMPLE DATA</span><h2>Recent Demonstration Transactions</h2></div><span className="muted-tag">No banking connectivity</span></div><div className="table-scroll"><table><thead><tr><th>Type</th><th>Amount</th><th>Hour</th><th>24h Activity</th><th>Risk Score</th><th>Status</th></tr></thead><tbody>{rows.map((row, index) => <tr key={index}><td><strong>{row.transaction.transaction_type}</strong></td><td>{currencies.format(row.transaction.amount)}</td><td>{String(row.transaction.hour_of_day).padStart(2, '0')}:00</td><td>{row.transaction.previous_transactions_24h} transactions</td><td>{row.analysis.risk_score} / 100</td><td><span className={`pill ${row.analysis.risk_level}`}>{row.analysis.risk_level.toUpperCase()}</span></td></tr>)}</tbody></table></div></section>
      {error && <p className="error" role="alert">{error}. Please ensure the backend server is running.</p>}
      <footer>Financial Fraud Detection & Prevention System · Graduation Research Prototype · No live payment processing</footer>
    </main>
  </div>;
}
export default App;
