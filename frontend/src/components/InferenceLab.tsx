import {useState,type FormEvent} from 'react';
import {predictML,type MLResult} from '../api';
const schemas={paysim:['step','amount','oldbalanceOrg','oldbalanceDest'],creditcard:['Time','Amount',...Array.from({length:28},(_,i)=>'V'+(i+1))]};
export default function InferenceLab(){
 const [dataset,setDataset]=useState<keyof typeof schemas>('paysim');
 const [values,setValues]=useState<Record<string,string>>({});
 const [result,setResult]=useState<MLResult|null>(null);
 const [error,setError]=useState('');
 const [busy,setBusy]=useState(false);
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setResult(null);setError('');try{setResult(await predictML(dataset,Object.fromEntries(schemas[dataset].map(k=>[k,Number(values[k])]))));}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 return <section className="panel" id="inference"><div className="panel-heading"><div><span className="eyebrow">TRAINED MODEL INFERENCE</span><h2>ML Inference Lab</h2></div><span className="muted-tag">Research only</span></div><p>Enter actual dataset-compatible features. Scores are not guaranteed fraud probabilities. Results are not saved to the rule-based ledger.</p><form className="form-grid" onSubmit={submit}><label className="field"><span>Dataset</span><select disabled={busy} value={dataset} onChange={e=>{setDataset(e.target.value as keyof typeof schemas);setValues({});setResult(null);setError('')}}><option value="paysim">PaySim</option><option value="creditcard">Credit Card</option></select></label>{schemas[dataset].map(k=><label className="field" key={k}><span>{k}</span><input required disabled={busy} type="number" step="any" value={values[k]??''} onChange={e=>{setValues(v=>({...v,[k]:e.target.value}));setResult(null)}}/></label>)}<button disabled={busy}>{busy?'Analyzing…':'Run trained model'}</button></form><div aria-live="polite">{error&&<p role="alert">{error}</p>}{result&&<div className="analysis"><h3>{result.suspected_fraud?'Suspected fraud — review':'Below review threshold'}</h3><p>{result.model}</p><p>Model score: {result.score.toFixed(6)} · Threshold: {result.threshold.toFixed(6)}</p><p>{result.score_kind}</p></div>}</div></section>
}
