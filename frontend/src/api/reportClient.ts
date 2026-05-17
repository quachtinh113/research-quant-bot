import type { MarketResearchReport } from '../types/marketResearch';

const API_BASE = 'http://localhost:8000';

export async function fetchHealthCheck(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch (error) {
    return false;
  }
}

export async function fetchLatestReport(): Promise<MarketResearchReport> {
  const res = await fetch(`${API_BASE}/reports/latest`);
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || `HTTP error! status: ${res.status}`);
  }
  return await res.json();
}
