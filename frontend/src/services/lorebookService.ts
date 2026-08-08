import type { LorebookEntry } from '../types';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    let detail = res.statusText || `HTTP ${res.status}`;
    try {
      const data = await res.json();
      if (data?.detail) {
        detail = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
      }
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export function listLorebook(): Promise<LorebookEntry[]> {
  return request<LorebookEntry[]>('/api/lorebook');
}

export function createLorebookEntry(entry: Partial<LorebookEntry>): Promise<LorebookEntry> {
  return request<LorebookEntry>('/api/lorebook', {
    method: 'POST',
    body: JSON.stringify(entry),
  });
}

export function updateLorebookEntry(id: string, entry: Partial<LorebookEntry>): Promise<LorebookEntry> {
  return request<LorebookEntry>(`/api/lorebook/${id}`, {
    method: 'PUT',
    body: JSON.stringify(entry),
  });
}

export function deleteLorebookEntry(id: string): Promise<void> {
  return request<void>(`/api/lorebook/${id}`, { method: 'DELETE' });
}
