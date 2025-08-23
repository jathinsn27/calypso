import React, { useState, useCallback, useRef, useEffect } from 'react';
import type { CalendarEvent, FamilyMember, ChatMessage, AgentResponse } from '../types';
import { getTaskAssignment } from '../services/geminiService';
import { FAMILY_MEMBERS } from '../constants';

interface SidebarProps {
  width: number;
  familyMembers: FamilyMember[];
  selectedMemberIds: string[];
  onMemberToggle: (id: string | 'all') => void;
  events: CalendarEvent[];
  currentDate: Date;
  onEventCreated: (event: CalendarEvent) => void;
}

const UsersIcon: React.FC<{ className?: string }> = ({ className }) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M17 21V19C17 16.7909 15.2091 15 13 15H5C2.79086 15 1 16.7909 1 19V21" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M9 11C11.2091 11 13 9.20914 13 7C13 4.79086 11.2091 3 9 3C6.79086 3 5 4.79086 5 7C5 9.20914 6.79086 11 9 11Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M23 21V19C22.9992 17.2953 21.8353 15.8211 20.242 15.284" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M16 3.13C16.9882 3.58751 17.8468 4.31289 18.5 5.2C19.529 6.61 20 8.28 20 10V11" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const SendIcon = ({className}: {className?: string}) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M22 2L11 13" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);
const MicIcon = ({className}: {className?: string}) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 1A3 3 0 0 0 9 4v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <line x1="12" y1="19" x2="12" y2="23" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const SparklesIcon: React.FC<{ className?: string }> = ({ className }) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 2L14.09 8.26L20 10.35L14.09 12.44L12 18.7L9.91 12.44L4 10.35L9.91 8.26L12 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M18.36 18.36L18.86 19.36L19.36 18.36L20.36 17.86L19.36 17.36L18.86 16.36L18.36 17.36L17.36 17.86L18.36 18.36Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M6.64001 6.64001L7.14001 7.64001L7.64001 6.64001L8.64001 6.14001L7.64001 5.64001L7.14001 4.64001L6.64001 5.64001L5.64001 6.14001L6.64001 6.64001Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const AvatarPanel: React.FC<Pick<SidebarProps, 'familyMembers' | 'selectedMemberIds' | 'onMemberToggle'>> = ({ familyMembers, selectedMemberIds, onMemberToggle }) => {
    const isAllSelected = selectedMemberIds.length === familyMembers.length;

    return (
      <div className="w-20 bg-[#111112] h-full flex flex-col items-center py-4 space-y-2 border-r border-slate-800 flex-shrink-0">
        <button
          onClick={() => onMemberToggle('all')}
          title={isAllSelected ? "Deselect All" : "Select All"}
          className={`w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200 border-2 ${isAllSelected ? 'bg-violet-500 border-violet-400' : 'bg-slate-700 border-transparent hover:bg-slate-600'}`}
        >
          <UsersIcon className={`w-6 h-6 ${isAllSelected ? 'text-white' : 'text-slate-300'}`} />
        </button>
        <div className="w-full px-4">
            <hr className="border-t border-slate-700 my-2"/>
        </div>
        {familyMembers.map(member => {
            const isSelected = selectedMemberIds.includes(member.id);
            return (
              <button key={member.id} onClick={() => onMemberToggle(member.id)} title={member.name}>
                <img
                  src={member.avatarUrl}
                  alt={member.name}
                  className={`w-12 h-12 rounded-full border-2 transition-all duration-200 ${isSelected ? 'border-violet-400 opacity-100' : 'border-transparent opacity-50 hover:opacity-100 hover:border-slate-500'}`}
                />
              </button>
            )
        })}
      </div>
    );
};

const ChatPanel: React.FC<Pick<SidebarProps, 'events' | 'currentDate' | 'familyMembers' | 'onEventCreated'>> = ({ events, currentDate, familyMembers, onEventCreated }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [prompt, setPrompt] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleAgentSubmit = useCallback(async (userPrompt: string) => {
    if (!userPrompt.trim()) return;

    const userMessage: ChatMessage = { id: `msg-${Date.now()}`, role: 'user', content: userPrompt };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setPrompt('');

    try {
      const allCalendars = familyMembers.map(member => ({
        owner: member.name,
        events: events
          .filter(e => e.ownerId === member.id)
          .map(e => ({ title: e.title, start: e.start.toISOString(), end: e.end.toISOString() })),
      }));

      const result = await getTaskAssignment(userPrompt, allCalendars, currentDate);
      
      const assistantMessage: ChatMessage = { 
        id: `msg-${Date.now()}-ai`, 
        role: 'assistant', 
        content: result.reasoning,
        result: result
      };
      setMessages(prev => [...prev, assistantMessage]);

      if (result.assignedPerson && result.startTime && result.endTime && result.taskTitle) {
        const assignee = FAMILY_MEMBERS.find(fm => fm.name === result.assignedPerson);
        if (assignee) {
          const newEvent: CalendarEvent = {
            id: `evt-${Date.now()}`,
            title: result.taskTitle,
            start: new Date(result.startTime),
            end: new Date(result.endTime),
            ownerId: assignee.id,
            participants: [assignee]
          };
          onEventCreated(newEvent);
        }
      }
    } catch (error) {
      console.error("Error with Gemini API:", error);
      const errorMessage: ChatMessage = {
          id: `msg-${Date.now()}-err`,
          role: 'assistant',
          content: "Sorry, I couldn't process that request. Please try again."
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  }, [events, currentDate, familyMembers, onEventCreated]);

  const handleSubmit = (e: React.FormEvent) => {
      e.preventDefault();
      handleAgentSubmit(prompt);
  };
    
  return (
    <div className="flex-1 flex flex-col h-full bg-[#1C1C1E] text-slate-300">
      <div className="p-4 border-b border-slate-800">
        <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <SparklesIcon className="w-5 h-5 text-violet-400" />
            <span>LifeOps Assistant</span>
        </h2>
      </div>
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {messages.length === 0 && !isLoading && (
            <div className="text-center text-slate-400 text-sm mt-8 space-y-3">
                <p className="font-semibold text-base mb-2">Welcome to your AI assistant!</p>
                <p>Try asking things like:</p>
                <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
                    <p className="text-slate-300 italic">"Who can pick up Max tomorrow at 3pm?"</p>
                </div>
            </div>
        )}
        {messages.map(msg => (
          <div key={msg.id} className={`flex items-start gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
                <div className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center flex-shrink-0 border border-slate-600">
                    <SparklesIcon className="w-5 h-5 text-violet-400" />
                </div>
            )}
            <div className={`max-w-xs p-3 rounded-2xl ${msg.role === 'user' ? 'bg-violet-600 text-white rounded-br-none' : 'bg-slate-800 text-slate-300 rounded-bl-none'}`}>
              <p className="whitespace-pre-wrap text-sm">{msg.content}</p>
              {msg.result?.assignedPerson && msg.result.startTime && msg.result.endTime && (
                  <div className="mt-2 pt-2 border-t border-slate-700 text-xs space-y-0.5 text-slate-400">
                      <p><strong>Task:</strong> {msg.result.taskTitle}</p>
                      <p><strong>For:</strong> {msg.result.assignedPerson}</p>
                  </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
            <div className="flex items-start gap-3 justify-start">
                <div className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center flex-shrink-0 border border-slate-600">
                     <SparklesIcon className="w-5 h-5 text-violet-400" />
                </div>
                <div className="max-w-xs p-3 rounded-2xl bg-slate-800 text-slate-300 rounded-bl-none">
                    <div className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-slate-400 rounded-full animate-pulse [animation-delay:-0.3s]"></div>
                        <div className="w-2 h-2 bg-slate-400 rounded-full animate-pulse [animation-delay:-0.15s]"></div>
                        <div className="w-2 h-2 bg-slate-400 rounded-full animate-pulse"></div>
                    </div>
                </div>
            </div>
        )}
        <div ref={chatEndRef} />
      </div>
      <div className="p-4 bg-[#1C1C1E] border-t border-slate-800">
        <form onSubmit={handleSubmit} className="relative">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={(e) => {
                if(e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit(e);
                }
            }}
            placeholder="Ask LifeOps..."
            className="w-full bg-slate-800 border border-slate-700 rounded-xl py-3 pl-4 pr-14 text-sm text-slate-300 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none"
            rows={2}
            disabled={isLoading}
          />
          <div className="absolute right-3 top-3 flex items-center">
              <button type="submit" className="p-2 rounded-lg bg-violet-600 text-white hover:bg-violet-500 disabled:bg-slate-600 transition-colors" disabled={!prompt.trim() || isLoading}>
                  <SendIcon className="w-5 h-5" />
              </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export const Sidebar: React.FC<SidebarProps> = ({ 
    width,
    familyMembers, 
    selectedMemberIds,
    onMemberToggle,
    events,
    currentDate,
    onEventCreated
}) => {
  return (
    <aside 
      style={{ width: `${width}px` }}
      className="h-full flex flex-shrink-0"
    >
      <AvatarPanel 
        familyMembers={familyMembers} 
        selectedMemberIds={selectedMemberIds}
        onMemberToggle={onMemberToggle} 
      />
      <ChatPanel 
         events={events}
         currentDate={currentDate}
         familyMembers={familyMembers}
         onEventCreated={onEventCreated}
      />
    </aside>
  );
};