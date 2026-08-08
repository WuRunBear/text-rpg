import type { CharacterCard, LorebookEntry } from '../types';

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

export function listCharacters(): Promise<CharacterCard[]> {
  return request<CharacterCard[]>('/api/characters');
}

export function getCharacter(id: string): Promise<CharacterCard> {
  return request<CharacterCard>(`/api/characters/${id}`);
}

export function createCharacter(card: Partial<CharacterCard> & { name: string }): Promise<CharacterCard> {
  return request<CharacterCard>('/api/characters', {
    method: 'POST',
    body: JSON.stringify(card),
  });
}

export function updateCharacter(id: string, card: Partial<CharacterCard> & { name: string }): Promise<CharacterCard> {
  return request<CharacterCard>(`/api/characters/${id}`, {
    method: 'PUT',
    body: JSON.stringify(card),
  });
}

export function deleteCharacter(id: string): Promise<void> {
  return request<void>(`/api/characters/${id}`, { method: 'DELETE' });
}

export interface ImportPromptResult {
  characters: CharacterCard[];
  lorebook: LorebookEntry[];
}

export function importPrompt(prompt: string, name?: string): Promise<ImportPromptResult> {
  return request<ImportPromptResult>('/api/import/prompt', {
    method: 'POST',
    body: JSON.stringify({ prompt, name: name || '' }),
  });
}
