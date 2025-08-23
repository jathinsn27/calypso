import React, { useState, useCallback, useRef, useEffect } from 'react';
import type { CalendarEvent, FamilyMember, ChatMessage, AgentResponse } from '../types';
import { getTaskAssignment } from '../services/geminiService';
import { FAMILY_MEMBERS } from '../constants';

interface ChatViewProps {
  events: CalendarEvent[];
  currentDate: Date;
  familyMembers: FamilyMember[];
  onEventCreated: (event: CalendarEvent) => void;
}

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
const LogoIcon: React.FC = () => (
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" className="text-slate-700">
      <path d="M16.625 8.125C16.625 10.334 15.174 12.176 13.375 12.75V12.75C15.174 13.324 16.625 15.166 16.625 17.375C16.625 20.084 14.509 22.25 12 22.25C9.491 22.25 7.375 20.084 7.375 17.375C7.375 15.166 8.826 13.324 10.625 12.75V12.75C8.826 12.176 7.375 10.334 7.375 8.125C7.375 5.416 9.491 3.25 12 3.25C14.509 3.25 16.625 5.416 16.625 8.125Z" stroke="currentColor" strokeWidth="1.5"/>
      <path d="M12 3.25V1.75" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <path d="M12 23.75V22.25" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
    </svg>
);


export const ChatView: React.FC<ChatViewProps> = ({ events, currentDate, familyMembers, onEventCreated }) => {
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
    <main className="flex-1 flex flex-col h-full bg-white text-slate-900">
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map(msg => (
          <div key={msg.id} className={`flex items-start gap-4 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
                <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center flex-shrink-0">
                    <LogoIcon />
                </div>
            )}
            <div className={`max-w-xl p-4 rounded-2xl ${msg.role === 'user' ? 'bg-violet-600 text-white rounded-br-none' : 'bg-slate-100 text-slate-800 rounded-bl-none'}`}>
              <p className="whitespace-pre-wrap">{msg.content}</p>
              {msg.result?.assignedPerson && msg.result.startTime && msg.result.endTime && (
                  <div className="mt-3 pt-3 border-t border-slate-200 text-sm">
                      <p><strong>Task:</strong> {msg.result.taskTitle}</p>
                      <p><strong>Assigned to:</strong> {msg.result.assignedPerson}</p>
                      <p><strong>Time:</strong> {new Date(msg.result.startTime).toLocaleString()} - {new Date(msg.result.endTime).toLocaleString()}</p>
                  </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
            <div className="flex items-start gap-4 justify-start">
                <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center flex-shrink-0">
                    <LogoIcon />
                </div>
                <div className="max-w-xl p-4 rounded-2xl bg-slate-100 text-slate-800 rounded-bl-none">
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
      <div className="mt-auto p-4 bg-white border-t border-slate-200">
        <form onSubmit={handleSubmit} className="max-w-3xl mx-auto relative">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={(e) => {
                if(e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit(e);
                }
            }}
            placeholder="Who can do pickup tomorrow at 3pm?"
            className="w-full bg-slate-100 border border-slate-300 rounded-xl p-4 pr-24 text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none"
            rows={1}
            disabled={isLoading}
          />
          <div className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center space-x-2">
              <button type="button" className="p-2 text-slate-500 hover:text-violet-600 transition-colors">
                  <MicIcon />
              </button>
              <button type="submit" className="p-2 rounded-lg bg-violet-600 text-white hover:bg-violet-500 disabled:bg-slate-300 transition-colors" disabled={!prompt.trim() || isLoading}>
                  <SendIcon />
              </button>
          </div>
        </form>
      </div>
    </main>
  );
};