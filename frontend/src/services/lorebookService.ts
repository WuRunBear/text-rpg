import type { LorebookEntry } from '../types';
import { apiFetch } from './authService';

function request<T>(url: string, options?: RequestInit): Promise<T> {
  return apiFetch<T>(url, options);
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
