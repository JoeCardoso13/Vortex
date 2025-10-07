export interface RequestData {
  method: string;
  path: string;
  timestamp: string;
  headers: Record<string, string>;
  body?: unknown;
  query_params: Record<string, string>;
}

export type BinUrl = string;

export interface VisibilityState {
  headers: 'visible' | 'hidden';
  body: 'visible' | 'hidden';
  queryParams: 'visible' | 'hidden';
}
