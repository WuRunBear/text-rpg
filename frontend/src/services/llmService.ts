import { apiFetch } from './authService';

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

export async function testConnection(): Promise<{ success: boolean; message: string }> {
  try {
    const data = await apiFetch<{ success?: boolean; message?: string }>('/api/test-connection', {
      method: 'POST',
      body: JSON.stringify({ base_url: '', api_key: '', model_name: '' }),
    });
    if (typeof data?.success === 'boolean') {
      return { success: data.success, message: data.message || '' };
    }
    return { success: false, message: '响应格式异常' };
  } catch (err: any) {
    return { success: false, message: `连接失败：${err.message || '未知错误'}` };
  }
}

export async function chat(sessionId: string, userInput: string, continueFlag = false): Promise<string> {
  const data = await apiFetch<{ content?: string }>('/api/chat', {
    method: 'POST',
    body: JSON.stringify({
      session_id: sessionId,
      user_input: userInput,
      continue: continueFlag,
    }),
  });

  if (typeof data.content === 'string' && data.content) {
    return data.content;
  }
  throw new Error('响应格式异常：未找到 content 字段');
}
