import type { CharacterExtensions, ChatTheme } from './types';

export const DEFAULT_CHAT_THEME: ChatTheme = {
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
};

export const PRESET_THEMES: ChatTheme[] = [
  DEFAULT_CHAT_THEME,
  {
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
  {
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
  {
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
  {
    headerGradient: 'linear-gradient(135deg, #065f46, #34d399)',
    primaryColor: '#059669',
    bubbleUserBg: '#065f46',
    bubbleUserText: '#ffffff',
    bubbleAiBg: '#ecfdf5',
    bubbleAiBorder: '#6ee7b7',
    cardBg: 'linear-gradient(135deg, #065f46, #34d399)',
    cardBorder: '#34d399',
    accentColor: '#064e3b',
    iconBg: '#d1fae5',
    iconColor: '#065f46',
    decorIcons: ['Leaf', 'Sprout', 'Sun', 'Cloud', 'Droplets', 'Mountain'],
  },
];

type ThemedEntity = { extensions?: Record<string, unknown> };

export function cardExtensions(entity: ThemedEntity): CharacterExtensions {
  return (entity.extensions ?? {}) as CharacterExtensions;
}

export function readCharacterTheme(entity: ThemedEntity): ChatTheme {
  const theme = cardExtensions(entity).theme;
  if (theme && typeof theme.primaryColor === 'string') {
    return { ...DEFAULT_CHAT_THEME, ...theme };
  }
  return DEFAULT_CHAT_THEME;
}

export function readCharacterSuggestions(entity: ThemedEntity): string[] {
  const list = cardExtensions(entity).suggestions;
  return Array.isArray(list) ? list.filter((s) => typeof s === 'string') : [];
}
