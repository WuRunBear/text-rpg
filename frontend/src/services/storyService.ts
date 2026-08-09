import type { Story } from '../types';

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

export function listStories(): Promise<Story[]> {
  return request<Story[]>('/api/stories');
}

export function getStory(id: string): Promise<Story> {
  return request<Story>(`/api/stories/${id}`);
}

export function createStory(story: Partial<Story> & { title: string }): Promise<Story> {
  return request<Story>('/api/stories', {
    method: 'POST',
    body: JSON.stringify(story),
  });
}

export function updateStory(id: string, story: Partial<Story> & { title: string }): Promise<Story> {
  return request<Story>(`/api/stories/${id}`, {
    method: 'PUT',
    body: JSON.stringify(story),
  });
}

export function deleteStory(id: string): Promise<void> {
  return request<void>(`/api/stories/${id}`, { method: 'DELETE' });
}
