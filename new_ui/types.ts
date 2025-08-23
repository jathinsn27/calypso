
export interface FamilyMember {
  id: string;
  name: string;
  avatarUrl: string;
  color: 'violet' | 'sky' | 'green' | 'amber';
}

export interface CalendarEvent {
  id: string;
  title: string;
  start: Date;
  end: Date;
  ownerId: string;
  participants?: Pick<FamilyMember, 'id' | 'name' | 'avatarUrl'>[];
}

export interface CalendarData {
  owner: string;
  events: {
    title: string;
    start: string;
    end: string;
  }[];
}

export interface AgentResponse {
  assignedPerson: string | null;
  taskTitle: string | null;
  startTime: string | null;
  endTime: string | null;
  reasoning: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  result?: AgentResponse;
}
