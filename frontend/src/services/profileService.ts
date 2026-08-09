import type { Profile } from '../types';
import { apiFetch } from './authService';

function request<T>(url: string, options?: RequestInit): Promise<T> {
  return apiFetch<T>(url, options);
}

export function getProfile(): Promise<Profile> {
  return request<Profile>('/api/profile');
}

export function updateProfile(updates: { name?: string; persona?: string }): Promise<Profile> {
  return request<Profile>('/api/profile', {
    method: 'PUT',
    body: JSON.stringify(updates),
  });
}
