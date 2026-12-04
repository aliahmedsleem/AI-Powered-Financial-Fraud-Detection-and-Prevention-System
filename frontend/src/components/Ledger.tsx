import { useEffect, useState } from 'react';
import { getLedger, reviewTransaction, type LedgerRow } from '../api';
export default function Ledger({revision}: {revision:number}) {
 const [rows,setRows]=useState<LedgerRow[]>([]);
 const [busy,setBusy]=useState(true);
 const [error,setError]=useState('');
 const [filter,setFilter]=useState('all');
 const [saving,setSaving]=useState(false);
 async function refresh(){setBusy(true);setError('');try{setRows(await getLedger());}catch(e){setError((e as Error).message);}finally{setBusy(false);}}
 useEffect(()=>{void refresh();},[revision]);
 async function review(id:number,status:'cleared'|'suspected_fraud'){
 if(!window.confirm('Record this final research review decision?'))return;
 setSaving(true);setError('');try{await reviewTransaction(id,status);await refresh();}catch(e){setError((e as Error).message);}finally{setSaving(false);}
 }
 const visible=rows.filter(r=>filter==='all'||r.review_status===filter);
 return <section className="panel table-panel ledger" id="ledger"><div className="panel-heading"><div><span className="eyebrow">PERSISTENT RESEARCH RECORDS</span><h2>Transaction ledger & review</h2><p className="muted">Latest 100 saved synthetic transactions · human review only</p></div><button className="secondary-button" disabled={busy||saving} onClick={()=>void refresh()}>Refresh ledger</button></div>
 <div className="table-tools"><label className="field"><span>Review status</span><select value={filter} onChange={e=>setFilter(e.target.value)}><option value="all">All records</option><option value="pending">Pending review</option><option value="cleared">Cleared</option><option value="suspected_fraud">Suspected fraud</option></select></label></div>
 {error&&<p className="error" role="alert">{error}</p>}
 {busy?<p role="status">Loading saved records…</p>:<div className="table-scroll" tabIndex={0} role="region" aria-label="Saved transactions"><table><thead><tr><th>ID</th><th>Type</th><th>Amount (USD)</th><th>Risk</th><th>Review status</th><th>Actions</th></tr></thead><tbody>{visible.map(r=><tr key={r.id}><td>#{r.id}</td><td>{r.transaction.transaction_type}</td><td>{r.transaction.amount.toLocaleString('en-US',{minimumFractionDigits:2})}</td><td><span className={'pill '+r.analysis.risk_level}>{r.analysis.risk_level} · {r.analysis.risk_score}</span></td><td>{r.review_status.replaceAll('_',' ')}</td><td>{r.review_status==='pending'?<div className="review-actions"><button className="secondary-button" disabled={saving} onClick={()=>void review(r.id,'cleared')}>Clear</button><button className="secondary-button" disabled={saving} onClick={()=>void review(r.id,'suspected_fraud')}>Flag</button></div>:'Reviewed'}</td></tr>)}</tbody></table>{!visible.length&&<p className="empty-table">No matching saved records. Analyze and save a synthetic transaction first.</p>}</div>}</section>;
}
