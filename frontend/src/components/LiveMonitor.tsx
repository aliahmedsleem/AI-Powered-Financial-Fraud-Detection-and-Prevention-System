import {useEffect,useRef,useState} from 'react';
import {Activity,AlertTriangle,Play,Square} from 'lucide-react';
import {generateTransaction,type Analysis,type SimulationProfile} from '../api';
type EventRow={id:number;analysis:Analysis};
export default function LiveMonitor({onSaved}:{onSaved:()=>void}){
 const [running,setRunning]=useState(false),[profile,setProfile]=useState<SimulationProfile>('mixed'),[intervalMs,setIntervalMs]=useState(3000),[events,setEvents]=useState<EventRow[]>([]),[total,setTotal]=useState(0),[high,setHigh]=useState(0),[error,setError]=useState('');
 const callback=useRef(onSaved);callback.current=onSaved;
 const busy=useRef(false);
 useEffect(()=>{
 if(!running)return;
 let active=true;let timer:ReturnType<typeof setTimeout>;
 async function tick(){
 if(!active)return;
 if(busy.current){timer=setTimeout(tick,intervalMs);return;}
 busy.current=true;
 try{const result=await generateTransaction(profile);if(active){setEvents(old=>[result,...old].slice(0,20));setTotal(n=>n+1);if(result.analysis.risk_level==='high')setHigh(n=>n+1);callback.current();}}
 catch(e){if(active){setError((e as Error).message);setRunning(false);}}
 finally{busy.current=false;if(active)timer=setTimeout(tick,intervalMs);}
 }
 timer=setTimeout(tick,intervalMs);
 return()=>{active=false;clearTimeout(timer);};
 },[running,profile,intervalMs]);
 return <section className="panel live-monitor" id="live"><div className="panel-heading"><div><span className="eyebrow">SYNTHETIC TRANSACTION STREAM</span><h2>Live monitoring</h2><p className="muted">Browser-controlled simulation · rule-based scoring</p></div><span className="muted-tag">{running?'Running':'Stopped'}</span></div>
 <div className="live-controls"><label className="field"><span>Simulation profile</span><select disabled={running} value={profile} onChange={e=>setProfile(e.target.value as SimulationProfile)}><option value="mixed">Mixed activity</option><option value="normal">Normal activity</option><option value="stress">High-risk stress test</option></select></label><label className="field"><span>Generation interval</span><select disabled={running} value={intervalMs} onChange={e=>setIntervalMs(Number(e.target.value))}><option value={1000}>1 second</option><option value={3000}>3 seconds</option><option value={5000}>5 seconds</option></select></label><button className="secondary-button live-toggle" onClick={()=>{setError('');setRunning(v=>!v);}}>{running?<Square size={16}/>:<Play size={16}/>} {running?'Stop simulation':'Start simulation'}</button></div>
 {error&&<p role="alert" className="error">{error}</p>}
 <div className="live-summary"><div><Activity size={18}/><span>Generated this session</span><strong>{total}</strong></div><div><AlertTriangle size={18}/><span>High-risk signals</span><strong>{high}</strong></div></div>
 <div className="table-scroll" tabIndex={0} role="region" aria-label="Simulation event stream"><table><thead><tr><th>Record</th><th>Time</th><th>Risk</th><th>Signal</th></tr></thead><tbody>{events.map(e=><tr key={e.id}><td>#{e.id}</td><td>{new Date(e.analysis.generated_at).toLocaleTimeString()}</td><td><span className={'pill '+e.analysis.risk_level}>{e.analysis.risk_level} · {e.analysis.risk_score}</span></td><td>{e.analysis.risk_level==='high'?'Review recommended':'Recorded'}</td></tr>)}</tbody></table>{!events.length&&<p className="empty-table">Start the simulator to see incoming records.</p>}</div><p className="disclaimer">Stopping prevents new requests; a request already in progress may still be saved. No real payments are processed.</p></section>;
}
