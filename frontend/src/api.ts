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
