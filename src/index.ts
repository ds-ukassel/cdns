import _cdns from './cdns.json' with {type: 'json'};

export interface CDN {
  name: string;
  homepage?: string;
  domains?: string[];
  headers?: Record<string, string | null>[];
  asns?: number[];
  ranges?: IPRange[];
  certificates?: string[];
  history?: CDNHistoryEvent[];
}

export interface CDNHistoryEvent {
  date: string;
  event: 'acquisition' | 'merger' | 'rebrand' | 'announcement' | 'company_rename' | 'asset_sale' | 'customer_contract_sale' | 'bankruptcy' | 'service_closure';
  subject: string;
  from?: string;
  to?: string;
}

export interface IPRange {
  range_type: 'ipv4' | 'ipv6' | 'combined';
  ranges?: string[];
  last_updated?: string; // ISO8601 date
  url?: string;
}

export const cdns: CDN[] = _cdns as CDN[];
export * from './domains.js';
export * from './headers.js';
