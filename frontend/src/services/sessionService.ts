import type { Session, SessionMessage, SessionSummary } from '../types';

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

export function createSession(
  roleId: string,
  roleName: string,
  systemPrompt: string,
  messages: SessionMessage[]
): Promise<Session> {
  return request<Session>('/api/sessions', {
    method: 'POST',
    body: JSON.stringify({ role_id: roleId, role_name: roleName, system_prompt: systemPrompt, messages }),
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
  updates: { role_name?: string; system_prompt?: string; messages?: SessionMessage[] }
): Promise<Session> {
  return request<Session>(`/api/sessions/${id}`, {
    method: 'PUT',
    body: JSON.stringify(updates),
  });
}
