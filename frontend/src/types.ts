export type RoleType = 'zhangxuefeng' | 'tongjincheng' | 'elonmusk' | 'custom' | 'divination';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export interface SessionMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface Session {
  id: string;
  role_id: string;
  role_name: string;
  system_prompt: string;
  character_id: string;
  summary: string;
  variables: Record<string, string>;
  messages: SessionMessage[];
  game_state: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface SessionSummary {
  id: string;
  role_id: string;
  role_name: string;
  character_id: string;
  created_at: string;
  updated_at: string;
}

export interface ChatTheme {
  headerGradient: string;
  primaryColor: string;
  bubbleUserBg: string;
  bubbleUserText: string;
  bubbleAiBg: string;
  bubbleAiBorder: string;
  cardBg: string;
  cardBorder: string;
  accentColor: string;
  iconBg: string;
  iconColor: string;
  decorIcons: string[];
}

export interface RoleConfig {
  id: RoleType;
  name: string;
  title: string;
  description: string;
  badge: string;
  avatarImg: string;
  suggestions: string[];
  theme: ChatTheme;
}

export interface CharacterCard {
  id: string;
  name: string;
  description: string;
  personality: string;
  scenario: string;
  first_mes: string;
  mes_example: string;
  system_prompt: string;
  post_history_instructions: string;
  creator_notes: string;
  alternate_greetings: string[];
  tags: string[];
  avatar_img: string;
  extensions: Record<string, unknown>;
}

export const ROLES: Record<RoleType, RoleConfig> = {
  zhangxuefeng: {
    id: 'zhangxuefeng',
    name: '张雪峰',
    title: '考研名师 · 志愿填报专家',
    description: '用就业数据说话，让普通家庭的孩子少走弯路。选择比努力更重要。',
    badge: '学业导师',
    avatarImg: '/avatars/zhangxuefeng.png',
    suggestions: ['帮我分析一下计算机专业', '考研该怎么选学校？', '文科生有什么好出路？', '普通家庭孩子该学什么？'],
    theme: {
      headerGradient: 'linear-gradient(135deg, #1e40af, #3b82f6)',
      primaryColor: '#2563eb',
      bubbleUserBg: '#1e40af',
      bubbleUserText: '#ffffff',
      bubbleAiBg: '#eff6ff',
      bubbleAiBorder: '#93c5fd',
      cardBg: 'linear-gradient(135deg, #1e40af, #3b82f6)',
      cardBorder: '#3b82f6',
      accentColor: '#1d4ed8',
      iconBg: '#dbeafe',
      iconColor: '#1e40af',
      decorIcons: ['GraduationCap', 'BookOpen', 'FileText', 'Target', 'Pen', 'Award'],
    },
  },
  tongjincheng: {
    id: 'tongjincheng',
    name: '童锦程',
    title: '深情祖师爷 · 情感导师',
    description: '说实话兄弟们，真诚才是最高级的套路。不讲鸡汤，只讲实话。',
    badge: '爱情导师',
    avatarImg: '/avatars/tongjincheng.png',
    suggestions: ['怎么追喜欢的女生？', '分手了怎么办？', '怎么判断她喜不喜欢我？', '恋爱中该不该考验对方？'],
    theme: {
      headerGradient: 'linear-gradient(135deg, #be185d, #f472b6)',
      primaryColor: '#db2777',
      bubbleUserBg: '#be185d',
      bubbleUserText: '#ffffff',
      bubbleAiBg: '#fdf2f8',
      bubbleAiBorder: '#f9a8d4',
      cardBg: 'linear-gradient(135deg, #be185d, #f472b6)',
      cardBorder: '#f472b6',
      accentColor: '#9d174d',
      iconBg: '#fce7f3',
      iconColor: '#be185d',
      decorIcons: ['Heart', 'Sparkles', 'Star', 'Flower2', 'Feather', 'Sun'],
    },
  },
  elonmusk: {
    id: 'elonmusk',
    name: 'Elon Musk',
    title: '第一性原理 · 财富战略家',
    description: '先算渐近极限，白痴指数是多少？物理定律是唯一硬约束。',
    badge: '财富导师',
    avatarImg: '/avatars/elonmusk.png',
    suggestions: ['这个成本结构合理吗？', '怎么用第一性原理分析？', '垂直整合有什么优势？', '如何快速迭代产品？'],
    theme: {
      headerGradient: 'linear-gradient(135deg, #92400e, #f59e0b)',
      primaryColor: '#d97706',
      bubbleUserBg: '#92400e',
      bubbleUserText: '#ffffff',
      bubbleAiBg: '#fffbeb',
      bubbleAiBorder: '#fcd34d',
      cardBg: 'linear-gradient(135deg, #92400e, #f59e0b)',
      cardBorder: '#f59e0b',
      accentColor: '#78350f',
      iconBg: '#fef3c7',
      iconColor: '#92400e',
      decorIcons: ['Rocket', 'Zap', 'Coins', 'Gem', 'TrendingUp', 'Crown'],
    },
  },
  custom: {
    id: 'custom',
    name: '自定义角色',
    title: '自由定义 · 你的专属AI',
    description: '上传素材，定义角色，创造你的专属AI对话伙伴。',
    badge: '自定义',
    avatarImg: '',
    suggestions: ['自定义你的角色吧'],
    theme: {
      headerGradient: 'linear-gradient(135deg, #5b21b6, #a78bfa)',
      primaryColor: '#7c3aed',
      bubbleUserBg: '#5b21b6',
      bubbleUserText: '#ffffff',
      bubbleAiBg: '#f5f3ff',
      bubbleAiBorder: '#c4b5fd',
      cardBg: 'linear-gradient(135deg, #5b21b6, #a78bfa)',
      cardBorder: '#a78bfa',
      accentColor: '#4c1d95',
      iconBg: '#ede9fe',
      iconColor: '#5b21b6',
      decorIcons: ['Sparkles', 'Wand2', 'Palette', 'Star', 'Magic', 'Shuffle'],
    },
  },
  divination: {
    id: 'divination',
    name: '灵境占卜师',
    title: '塔罗占卜 · 命运解读',
    description: '星辰为汝排列，命运之轮缓缓转动。让灵境占卜师为你揭示隐藏的真相。',
    badge: '塔罗占卜',
    avatarImg: '/images/divination-avatar.png',
    suggestions: ['🔮 今日运势如何？', '💕 帮我占卜爱情', '💼 事业运势如何？', '🌙 我想问一个问题'],
    theme: {
      headerGradient: 'linear-gradient(135deg, #4c1d95, #7c3aed, #a78bfa)',
      primaryColor: '#7c3aed',
      bubbleUserBg: '#6d28d9',
      bubbleUserText: '#ffffff',
      bubbleAiBg: '#f5f3ff',
      bubbleAiBorder: '#c4b5fd',
      cardBg: 'linear-gradient(135deg, #4c1d95, #7c3aed)',
      cardBorder: '#a78bfa',
      accentColor: '#4c1d95',
      iconBg: '#ede9fe',
      iconColor: '#7c3aed',
      decorIcons: ['Sparkles', 'Star', 'Moon', 'Sun', 'Eye', 'Gem'],
    },
  },
};
