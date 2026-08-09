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
  story_id: string;
  summary: string;
  variables: Record<string, string>;
  messages: SessionMessage[];
  game_state: GameState;
  created_at: string;
  updated_at: string;
}

export interface SessionSummary {
  id: string;
  role_id: string;
  role_name: string;
  character_id: string;
  story_id: string;
  created_at: string;
  updated_at: string;
}

export interface GameState {
  variables: Record<string, unknown>;
  goals: { id: number; description: string; status: boolean }[];
  current_location: string;
  inventory: string[];
}

export type StoryMode = 'novel' | 'rpg';
export type Viewpoint = 'protagonist' | 'director';

export interface NpcRole {
  npc_id: string;
  role: string;
  intro: string;
}

export interface Story {
  id: string;
  title: string;
  mode: StoryMode;
  viewpoint: Viewpoint;
  genre: string;
  world_setting: string;
  style: string;
  opening: string;
  protagonist: string;
  system_prompt: string;
  post_history_instructions: string;
  cast: NpcRole[];
  lorebook_entry_ids: string[];
  tags: string[];
  avatar_img: string;
  extensions: Record<string, unknown>;
  created_at: string;
  updated_at: string;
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

export interface Npc {
  id: string;
  name: string;
  role: string;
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

export interface CharacterExtensions {
  theme?: ChatTheme;
  suggestions?: string[];
  [key: string]: unknown;
}

export interface LorebookEntry {
  id: string;
  name: string;
  keys: string[];
  content: string;
  enabled: boolean;
  constant: boolean;
  selective: boolean;
  priority: number;
  insertion_order: number;
  position: 'before_char' | 'after_char';
  recursive: boolean;
}

export interface Profile {
  user_id: string;
  name: string;
  persona: string;
}
