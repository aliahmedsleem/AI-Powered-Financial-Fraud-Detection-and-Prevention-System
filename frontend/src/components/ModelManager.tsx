import {useEffect,useState} from 'react';
import {BrainCircuit} from 'lucide-react';
import {getModels,type ModelEntry} from '../api';
export default function ModelManager(){
 const [rows,setRows]=useState<ModelEntry[]>([]),[busy,setBusy]=useState(true),[error,setError]=useState(''),[dataset,setDataset]=useState('creditcard');
 async function refresh(){setBusy(true);setError('');try{setRows(await getModels());}catch(e){setError((e as Error).message);}finally{setBusy(false);}}
 useEffect(()=>{void refresh();},[]);
 const visible=rows.filter(r=>r.dataset===dataset);
 return <section className="panel model-manager" id="models"><div className="panel-heading"><div><span className="eyebrow">BENCHMARK EVALUATION</span><h2>Model management</h2><p className="muted">Offline model artifacts and held-out test metrics</p></div><button className="secondary-button" disabled={busy} onClick={()=>void refresh()}>Refresh models</button></div><label className="field"><span>Dataset</span><select value={dataset} onChange={e=>setDataset(e.target.value)}><option value="creditcard">Credit Card Fraud</option><option value="paysim">PaySim</option></select></label>{error&&<p role="alert" className="error">{error}</p>}{busy?<p role="status">Loading model registry…</p>:<div className="model-grid">{visible.map(r=><article className="model-card" key={r.model}><BrainCircuit size={24} color="#2DD4BF"/><h3>{r.model.replaceAll('_',' ')}</h3><span className="muted-tag">{r.status==='reported'?'Artifact and report found':'Not ready'}</span>{r.metrics?<div className="model-metrics">{(['average_precision','precision','recall','f1'] as const).map(k=><div key={k}><span>{k.replaceAll('_',' ')}</span><strong>{(r.metrics![k]*100).toFixed(2)}%</strong></div>)}</div>:<p className="muted">Run offline training to generate evaluation metrics.</p>}</article>)}</div>}<p className="disclaimer">Local reports are not proof of artifact integrity. Models are not yet connected to the live simulator.</p></section>;
}
