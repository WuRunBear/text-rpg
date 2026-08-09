import type { LorebookEntry, Npc } from '../types';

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

export function listNpcs(): Promise<Npc[]> {
  return request<Npc[]>('/api/npcs');
}

export function getNpc(id: string): Promise<Npc> {
  return request<Npc>(`/api/npcs/${id}`);
}

export function createNpc(npc: Partial<Npc> & { name: string }): Promise<Npc> {
  return request<Npc>('/api/npcs', {
    method: 'POST',
    body: JSON.stringify(npc),
  });
}

export function updateNpc(id: string, npc: Partial<Npc> & { name: string }): Promise<Npc> {
  return request<Npc>(`/api/npcs/${id}`, {
    method: 'PUT',
    body: JSON.stringify(npc),
  });
}

export function deleteNpc(id: string): Promise<void> {
  return request<void>(`/api/npcs/${id}`, { method: 'DELETE' });
}

export interface ImportPromptResult {
  npcs: Npc[];
  lorebook: LorebookEntry[];
}

export function importPrompt(prompt: string, name?: string): Promise<ImportPromptResult> {
  return request<ImportPromptResult>('/api/import/prompt', {
    method: 'POST',
    body: JSON.stringify({ prompt, name: name || '' }),
  });
}
