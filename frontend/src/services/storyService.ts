import type { Story } from '../types';
import { apiFetch } from './authService';

function request<T>(url: string, options?: RequestInit): Promise<T> {
  return apiFetch<T>(url, options);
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
