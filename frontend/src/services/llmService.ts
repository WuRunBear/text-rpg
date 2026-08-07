import type { Message } from '../types';

export interface LLMConfig {
  baseUrl: string;
  apiKey: string;
  modelName: string;
}

const STORAGE_KEY = 'ai-roleplay-llm-config';
const QUICK_CONFIGS_KEY = 'ai-roleplay-quick-configs';

export interface NamedLLMConfig {
  id: string;
  name: string;
  baseUrl: string;
  apiKey: string;
  modelName: string;
  updatedAt: number;
}

export function saveLLMConfig(config: LLMConfig): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
}

export function loadLLMConfig(): LLMConfig | null {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as LLMConfig;
  } catch {
    return null;
  }
}

export function saveQuickConfig(config: LLMConfig, name: string): void {
  const configs = loadQuickConfigs();
  const existing = configs.find(c => c.name === name);
  const newConfig: NamedLLMConfig = {
    id: existing?.id || Date.now().toString(),
    name,
    baseUrl: config.baseUrl,
    apiKey: config.apiKey,
    modelName: config.modelName,
    updatedAt: Date.now(),
  };
  if (existing) {
    const idx = configs.indexOf(existing);
    configs[idx] = newConfig;
  } else {
    configs.unshift(newConfig);
  }
  localStorage.setItem(QUICK_CONFIGS_KEY, JSON.stringify(configs));
}

export function loadQuickConfigs(): NamedLLMConfig[] {
  const raw = localStorage.getItem(QUICK_CONFIGS_KEY);
  if (!raw) return [];
  try {
    return JSON.parse(raw) as NamedLLMConfig[];
  } catch {
    return [];
  }
}

export function deleteQuickConfig(id: string): void {
  const configs = loadQuickConfigs().filter(c => c.id !== id);
  localStorage.setItem(QUICK_CONFIGS_KEY, JSON.stringify(configs));
}

export async function testConnection(config: LLMConfig): Promise<{ success: boolean; message: string }> {
  try {
    const res = await fetch(config.baseUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${config.apiKey}`,
      },
      body: JSON.stringify({
        model: config.modelName,
        messages: [{ role: 'user', content: '你好' }],
        max_tokens: 50,
        temperature: 0.5,
      }),
    });

    if (!res.ok) {
      const text = await res.text().catch(() => '');
      return { success: false, message: `HTTP ${res.status}: ${text || res.statusText}` };
    }

    const data = await res.json();
    if (data.choices && data.choices.length > 0) {
      return { success: true, message: `连接成功！模型回复：${data.choices[0].message?.content?.slice(0, 50) || '(无内容)'}` };
    }
    return { success: false, message: '响应格式异常：未找到 choices 字段' };
  } catch (err: any) {
    return { success: false, message: `连接失败：${err.message || '未知错误'}` };
  }
}

export async function chat(
  config: LLMConfig,
  systemPrompt: string,
  history: Message[],
  userInput: string
): Promise<string> {
  const messages: { role: string; content: string }[] = [
    { role: 'system', content: systemPrompt },
  ];

  for (const msg of history) {
    messages.push({
      role: msg.role === 'user' ? 'user' : 'assistant',
      content: msg.content,
    });
  }

  messages.push({ role: 'user', content: userInput });

  const res = await fetch(config.baseUrl, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${config.apiKey}`,
    },
    body: JSON.stringify({
      model: config.modelName,
      messages,
      temperature: 0.8,
      max_tokens: 2048,
    }),
  });

  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(`API请求失败 HTTP ${res.status}: ${text || res.statusText}`);
  }

  const data = await res.json();
  if (data.choices && data.choices.length > 0) {
    return data.choices[0].message?.content || '（模型未返回内容）';
  }
  throw new Error('响应格式异常：未找到 choices 字段');
}
