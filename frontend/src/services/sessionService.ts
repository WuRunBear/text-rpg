import type { Session, SessionMessage, SessionSummary } from '../types';
import { apiFetch } from './authService';

function request<T>(url: string, options?: RequestInit): Promise<T> {
  return apiFetch<T>(url, options);
}

export function createSession(characterId: string): Promise<Session> {
  return request<Session>('/api/sessions', {
    method: 'POST',
    body: JSON.stringify({ character_id: characterId }),
  });
}

export function createStorySession(storyId: string): Promise<Session> {
  return request<Session>('/api/sessions', {
    method: 'POST',
    body: JSON.stringify({ story_id: storyId }),
  });
}

export function getSession(id: string): Promise<Session> {
  return request<Session>(`/api/sessions/${id}`);
}

export function listSessions(): Promise<SessionSummary[]> {
  return request<SessionSummary[]>('/api/sessions');
}

export function deleteSession(id: string): Promise<void> {
  return request<void>(`/api/sessions/${id}`, { method: 'DELETE' });
}

export function updateSession(
  id: string,
  updates: { role_name?: string; system_prompt?: string; messages?: SessionMessage[]; variables?: Record<string, string> }
): Promise<Session> {
  return request<Session>(`/api/sessions/${id}`, {
    method: 'PUT',
    body: JSON.stringify(updates),
  });
}
