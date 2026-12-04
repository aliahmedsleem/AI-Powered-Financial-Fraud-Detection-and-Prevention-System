import {useState,type FormEvent,type ReactNode} from 'react';
import {ShieldCheck} from 'lucide-react';
import {login,setAccessToken} from '../api';
export default function AuthGate({children}:{children:ReactNode}){
 const [signed,setSigned]=useState(false),[username,setUsername]=useState('analyst'),[password,setPassword]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState('');
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setError('');try{setAccessToken(await login(username,password));setPassword('');setSigned(true);}catch(e){setError((e as Error).message);}finally{setBusy(false);}}
 if(signed)return <><div className="session-bar"><span>Analyst session · research environment</span><button className="secondary-button" onClick={()=>{setAccessToken('');setSigned(false);}}>Sign out</button></div>{children}</>;
 return <div className="auth-screen"><form className="panel auth-panel" onSubmit={submit}><ShieldCheck size={40} color="#2DD4BF"/><span className="eyebrow">FRAUDGUARD · SECURE WORKSPACE</span><h1>Welcome back</h1><p className="muted">Sign in to access the research transaction ledger.</p><label className="field"><span>Username</span><input autoComplete="username" required value={username} onChange={e=>setUsername(e.target.value)}/></label><label className="field"><span>Password</span><input type="password" autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)}/></label>{error&&<p role="alert" className="error">{error}</p>}<button className="secondary-button" disabled={busy}>{busy?'Signing in…':'Sign in'}</button></form></div>;
}
