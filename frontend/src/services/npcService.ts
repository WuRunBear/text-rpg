import type { LorebookEntry, Npc, Story } from '../types';
import { apiFetch } from './authService';

function request<T>(url: string, options?: RequestInit): Promise<T> {
  return apiFetch<T>(url, options);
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
  story: Story;
  npcs: Npc[];
  lorebook: LorebookEntry[];
}

export function importPrompt(prompt: string, name?: string): Promise<ImportPromptResult> {
  return request<ImportPromptResult>('/api/import/prompt', {
    method: 'POST',
    body: JSON.stringify({ prompt, name: name || '' }),
  });
}
