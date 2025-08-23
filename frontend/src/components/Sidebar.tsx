import React, { useState, useCallback, useRef, useEffect } from 'react';
import type { CalendarEvent, FamilyMember, ChatMessage, AgentResponse } from '@/types';
import { UsersIcon, SparklesIcon, SendIcon, ChecklistIcon, ChevronLeftIcon, ChevronRightIcon } from '@/components/Icons';
import { ChecklistPanel } from '@/components/ChecklistPanel';
import { FAMILY_MEMBERS } from '@/constants';
import { assignTask } from '@/services/api';

interface SidebarProps {
  width: number;
  familyMembers: FamilyMember[];
  selectedMemberIds: string[];
  onMemberToggle: (id: string | 'all') => void;
  events: CalendarEvent[];
  currentDate: Date;
  onEventCreated: (event: CalendarEvent) => void;
  isCollapsed?: boolean;
  onToggleSidebar?: () => void;
}

const AvatarPanel: React.FC<Pick<SidebarProps, 'familyMembers' | 'selectedMemberIds' | 'onMemberToggle' | 'isCollapsed' | 'onToggleSidebar'>> = ({ 
  familyMembers, 
  selectedMemberIds, 
  onMemberToggle,
  isCollapsed,
  onToggleSidebar
}) => {
  const isAllSelected = selectedMemberIds.length === familyMembers.length;

  return (
    <div className="w-20 bg-[#111112] h-full flex flex-col items-center py-4 space-y-2 border-r border-slate-800 flex-shrink-0">
      <button
        onClick={() => onMemberToggle('all')}
        title={isAllSelected ? "Deselect All" : "Select All"}
        className={`w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200 border-2 ${
          isAllSelected 
            ? 'bg-violet-500 border-violet-400' 
            : 'bg-slate-700 border-transparent hover:bg-slate-600'
        }`}
      >
        <UsersIcon className={`w-6 h-6 ${isAllSelected ? 'text-white' : 'text-slate-300'}`} />
      </button>
      <div className="w-full px-4">
        <hr className="border-t border-slate-700 my-2"/>
      </div>
      {familyMembers.map(member => {
        const isSelected = selectedMemberIds.includes(member.id);
        return (
          <div key={member.id} className="flex flex-col items-center group">
            <button 
              onClick={() => onMemberToggle(member.id)} 
              title={`${member.name} (${member.age ? `${member.age} years old` : member.role})`}
              className="relative"
            >
              <img
                src={member.avatarUrl}
                alt={member.name}
                className={`w-12 h-12 rounded-full border-2 transition-all duration-200 object-cover shadow-md ${
                  isSelected 
                    ? 'border-violet-400 opacity-100 ring-2 ring-violet-400/30' 
                    : 'border-transparent opacity-60 hover:opacity-100 hover:border-slate-500'
                }`}
              />
              {member.emoji && (
                <div className="absolute -bottom-1 -right-1 text-xs bg-white rounded-full w-5 h-5 flex items-center justify-center shadow-sm border border-slate-200">
                  {member.emoji}
                </div>
              )}
            </button>
            <div className="text-xs text-slate-400 mt-1 text-center opacity-0 group-hover:opacity-100 transition-opacity">
              {member.name.split(' ')[0]}
            </div>
          </div>
        )
      })}
      {isCollapsed && onToggleSidebar && (
        <div className="w-full px-4 mt-4">
          <hr className="border-t border-slate-700 my-2"/>
          <button
            onClick={onToggleSidebar}
            className="w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200 bg-slate-700 border-2 border-transparent hover:bg-slate-600"
            title="Show chat"
          >
            <ChevronRightIcon className="w-6 h-6 text-slate-300" />
          </button>
        </div>
      )}
    </div>
  );
};

const ChatPanel: React.FC<Pick<SidebarProps, 'events' | 'currentDate' | 'familyMembers' | 'onEventCreated' | 'onToggleSidebar'>> = ({ 
  events, 
  currentDate, 
  familyMembers, 
  onEventCreated,
  onToggleSidebar
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [prompt, setPrompt] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isChecklistPanelOpen, setIsChecklistPanelOpen] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleAgentSubmit = useCallback(async (userPrompt: string) => {
    if (!userPrompt.trim()) return;

    const userMessage: ChatMessage = { 
      id: `msg-${Date.now()}`, 
      role: 'user', 
      content: userPrompt,
      timestamp: new Date()
    };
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

      const result = await assignTask(userPrompt, allCalendars, currentDate);
      
      const assistantMessage: ChatMessage = { 
        id: `msg-${Date.now()}-ai`, 
        role: 'assistant', 
        content: result.reasoning,
        result: result,
        timestamp: new Date()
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
      console.error("Error with AI task assignment:", error);
      const errorMessage: ChatMessage = {
        id: `msg-${Date.now()}-err`,
        role: 'assistant',
        content: "Sorry, I couldn't process that request. Please try again.",
        timestamp: new Date()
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
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <SparklesIcon className="w-5 h-5 text-violet-400" />
            <span>Family Helper</span>
          </h2>
          <div className="flex items-center gap-1">
            <button
              onClick={() => setIsChecklistPanelOpen(true)}
              className="p-2 text-slate-400 hover:text-white transition-colors rounded-lg hover:bg-slate-800"
              title="Generate Checklist"
            >
              <ChecklistIcon className="w-5 h-5" />
            </button>
            {onToggleSidebar && (
              <button
                onClick={onToggleSidebar}
                className="p-2 text-slate-400 hover:text-white transition-colors rounded-lg hover:bg-slate-800"
                title="Hide sidebar"
              >
                <ChevronLeftIcon className="w-5 h-5" />
              </button>
            )}
          </div>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-4 space-y-6 scrollbar-thin">
        {messages.length === 0 && !isLoading && (
          <div className="text-center text-slate-400 text-sm mt-8 space-y-3">
            <div className="text-2xl mb-3">👨‍👩‍👧‍👦</div>
            <p className="font-semibold text-base mb-2">Hi Johnson Family!</p>
            <p className="text-xs">I'm here to help coordinate your family activities. Try asking:</p>
            <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
              <p className="text-slate-300 italic">"Who can pick up Alex from soccer practice?"</p>
            </div>
            <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
              <p className="text-slate-300 italic">"Plan our family movie night"</p>
            </div>
            <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
              <p className="text-slate-300 italic">"What's everyone doing this weekend?"</p>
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
            <div className={`max-w-xs p-3 rounded-2xl ${
              msg.role === 'user' 
                ? 'bg-violet-600 text-white rounded-br-none' 
                : 'bg-slate-800 text-slate-300 rounded-bl-none'
            }`}>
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
            placeholder="Ask Calypso..."
            className="w-full bg-slate-800 border border-slate-700 rounded-xl py-3 pl-4 pr-14 text-sm text-slate-300 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none"
            rows={2}
            disabled={isLoading}
          />
          <div className="absolute right-3 top-3 flex items-center">
            <button 
              type="submit" 
              className="p-2 rounded-lg bg-violet-600 text-white hover:bg-violet-500 disabled:bg-slate-600 transition-colors" 
              disabled={!prompt.trim() || isLoading}
            >
              <SendIcon className="w-5 h-5" />
            </button>
          </div>
        </form>
      </div>

      <ChecklistPanel
        isOpen={isChecklistPanelOpen}
        onClose={() => setIsChecklistPanelOpen(false)}
      />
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
  onEventCreated,
  isCollapsed,
  onToggleSidebar
}) => {
  return (
    <aside 
      style={{ width: isCollapsed ? '80px' : `${width}px` }}
      className="h-full flex flex-shrink-0 transition-all duration-300 ease-in-out"
    >
      <AvatarPanel 
        familyMembers={familyMembers} 
        selectedMemberIds={selectedMemberIds}
        onMemberToggle={onMemberToggle}
        isCollapsed={isCollapsed}
        onToggleSidebar={onToggleSidebar}
      />
      <div 
        className={`transition-all duration-300 ease-in-out ${
          isCollapsed ? 'w-0 opacity-0 overflow-hidden' : 'flex-1 opacity-100'
        }`}
      >
        <ChatPanel 
           events={events}
           currentDate={currentDate}
           familyMembers={familyMembers}
           onEventCreated={onEventCreated}
           onToggleSidebar={onToggleSidebar}
        />
      </div>
    </aside>
  );
};