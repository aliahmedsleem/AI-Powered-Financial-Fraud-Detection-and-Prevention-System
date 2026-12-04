export type TransactionType = 'PAYMENT' | 'TRANSFER' | 'CASH_OUT' | 'DEBIT' | 'CASH_IN';
export interface Transaction {
  amount: number;
  transaction_type: TransactionType;
  hour_of_day: number;
  previous_transactions_24h: number;
  account_age_days: number;
  international: boolean;
}
export interface Factor { code: string; description: string; points: number; }
export interface Analysis {
  risk_score: number;
  risk_level: 'low' | 'medium' | 'high';
  recommended_action: string;
  method: string;
  model_trained: boolean;
  factors: Factor[];
  generated_at: string;
}
export interface DemoRow { transaction: Transaction; analysis: Analysis; }
export async function getDemo(): Promise<DemoRow[]> {
  const response = await fetch('/api/v1/transactions/demo');
  if (!response.ok) throw new Error('Failed to load demo transactions');
  const body: { items: DemoRow[] } = await response.json();
  return body.items;
}
export async function scoreTransaction(transaction: Transaction): Promise<Analysis> {
  const response = await fetch('/api/v1/transactions/analyze', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(transaction),
  });
  if (!response.ok) throw new Error('Transaction analysis failed');
  return response.json();
}

let accessToken = '';
export function setAccessToken(token: string) { accessToken = token; }
function authHeaders() { return {Authorization: 'Bearer '+accessToken}; }
export async function login(username:string,password:string):Promise<string> { const r=await fetch('/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username,password})}); if(!r.ok) throw new Error(r.status===503?'Server authentication is not configured':'Sign-in failed'); return (await r.json()).access_token; }
export interface LedgerRow extends DemoRow { id: number; review_status: 'pending' | 'cleared' | 'suspected_fraud'; }
export async function getLedger(): Promise<LedgerRow[]> {
  const response = await fetch('/api/v1/ledger',{headers:authHeaders()});
  if (!response.ok) throw new Error('Unable to load saved transactions');
  return response.json();
}
export async function saveTransaction(transaction: Transaction): Promise<{id: number; analysis: Analysis}> {
  const response = await fetch('/api/v1/ledger', {method:'POST', headers:{'Content-Type':'application/json',...authHeaders()}, body:JSON.stringify(transaction)});
  if (!response.ok) throw new Error('Unable to save transaction');
  return response.json();
}
export async function reviewTransaction(id: number, status: 'cleared' | 'suspected_fraud') {
  const response = await fetch('/api/v1/ledger/'+id+'/review', {method:'PATCH',headers:{'Content-Type':'application/json',...authHeaders()},body:JSON.stringify({status})});
  if (!response.ok) throw new Error('Review failed; refresh the ledger before retrying');
}

export type SimulationProfile = 'mixed' | 'normal' | 'stress';
export async function generateTransaction(profile: SimulationProfile): Promise<{id:number;analysis:Analysis}> {
 const response=await fetch('/api/v1/simulator/generate',{method:'POST',headers:{'Content-Type':'application/json',...authHeaders()},body:JSON.stringify({profile})});
 if(!response.ok)throw new Error('Simulation request failed. Check your session and server.');
 return response.json();
}

export interface FraudAlert {id:number;transaction_id:number;risk_score:number;created_at:string;acknowledged:boolean}
export async function getAlerts(unread:boolean):Promise<{unread_count:number;items:FraudAlert[]}> {
 const r=await fetch('/api/v1/alerts?unread='+unread,{headers:authHeaders()});
 if(!r.ok)throw new Error('Unable to load alerts');
 return r.json();
}
export async function acknowledgeAlert(id:number){
 const r=await fetch('/api/v1/alerts/'+id+'/acknowledge',{method:'PATCH',headers:authHeaders()});
 if(!r.ok)throw new Error('Unable to acknowledge alert');
}

export interface DatasetEntry {name:string;filename:string;available:boolean}
export interface DatasetAudit extends DatasetEntry {size_bytes:number|null;rows:number|null;fraud_rows:number|null;sha256:string|null;valid:boolean;error:string|null}
export async function getDatasets():Promise<DatasetEntry[]> {const r=await fetch('/api/v1/datasets',{headers:authHeaders()});if(!r.ok)throw new Error('Unable to load datasets');return r.json();}
export async function inspectDataset(name:string):Promise<DatasetAudit> {const r=await fetch('/api/v1/datasets/'+encodeURIComponent(name)+'/inspect',{method:'POST',headers:authHeaders()});if(!r.ok)throw new Error('Dataset inspection failed');return r.json();}

export interface ModelEntry {dataset:string;model:string;artifact_available:boolean;status:'reported'|'not_ready';metrics:Record<'average_precision'|'precision'|'recall'|'f1'|'threshold',number>|null}
export async function getModels():Promise<ModelEntry[]> {const r=await fetch('/api/v1/models',{headers:authHeaders()});if(!r.ok)throw new Error('Unable to load model registry');return r.json();}

export interface MLResult {dataset:string;model:string;score:number;threshold:number;suspected_fraud:boolean;model_trained:boolean;score_kind:string}
export async function predictML(dataset:string,features:Record<string,number>):Promise<MLResult>{const r=await fetch('/api/v1/inference/predict',{method:'POST',headers:{'Content-Type':'application/json',...authHeaders()},body:JSON.stringify({dataset,features})});if(!r.ok)throw new Error(r.status===503?'Trained local model unavailable':r.status===422?'Invalid feature values':'Inference request failed');return r.json();}

export interface ExplainedResult extends MLResult {explanation:{method:string;output:string;baseline:number;raw_score:number;reconstructed_score:number;features:{name:string;value:number;contribution:number}[]}}
export async function explainML(dataset:string,features:Record<string,number>):Promise<ExplainedResult>{const r=await fetch('/api/v1/inference/explain',{method:'POST',headers:{'Content-Type':'application/json',...authHeaders()},body:JSON.stringify({dataset,features})});if(!r.ok)throw new Error(r.status===503?'Local model or SHAP unavailable':r.status===422?'Invalid explanation input':'Explanation request failed');return r.json();}

export interface MLRow {id:number;features:Record<string,number>;prediction:MLResult;created_at:string;review_status:string}
export async function mlMonitorRequest(path:string,method='GET',body?:object){const r=await fetch('/api/v1/ml-monitor'+path,{method,headers:{...authHeaders(),'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});if(!r.ok)throw new Error(r.status===503?'Trained model unavailable':r.status===409?'Already reviewed; refresh':'AI monitoring request failed');return r.json();}
