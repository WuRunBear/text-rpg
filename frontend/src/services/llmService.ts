import type { Message } from '../types';

export interface LLMConfig {
  modelName: string;
}

const STORAGE_KEY = 'ai-roleplay-llm-config';

export function saveLLMConfig(config: LLMConfig): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
}

export function loadLLMConfig(): LLMConfig | null {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    const data = JSON.parse(raw);
    const modelName = typeof data?.modelName === 'string' ? data.modelName.trim() : '';
    if (!modelName) return null;
    return { modelName };
  } catch {
    return null;
  }
}

async function parseError(res: Response): Promise<string> {
  try {
    const data = await res.json();
    if (data?.detail) {
      return typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
    }
  } catch {
    // ignore
  }
  return res.statusText || `HTTP ${res.status}`;
}

export async function testConnection(): Promise<{ success: boolean; message: string }> {
  try {
    const res = await fetch('/api/test-connection', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ base_url: '', api_key: '', model_name: '' }),
    });
    const data = await res.json().catch(() => ({}));
    if (res.ok && typeof data.success === 'boolean') {
      return { success: data.success, message: data.message || '' };
    }
    return { success: false, message: await parseError(res) };
  } catch (err: any) {
    return { success: false, message: `连接失败：${err.message || '未知错误'}` };
  }
}

export async function chat(
  systemPrompt: string,
  history: Message[],
  userInput: string
): Promise<string> {
  const res = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      system_prompt: systemPrompt,
      history: history.map((m) => ({ role: m.role, content: m.content })),
      user_input: userInput,
    }),
  });

  if (!res.ok) {
    throw new Error(await parseError(res));
  }

  const data = await res.json();
  if (typeof data.content === 'string' && data.content) {
    return data.content;
  }
  throw new Error('响应格式异常：未找到 content 字段');
}
