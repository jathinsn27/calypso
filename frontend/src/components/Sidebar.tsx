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
  agentMessages?: any[];
  onAgentActivity?: (activity: string, details?: any) => void;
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
    <div className="w-20 bg-gray-100/60 h-full flex flex-col items-center py-3 space-y-2 border-r border-gray-200/40 flex-shrink-0">
      <button
        onClick={() => onMemberToggle('all')}
        title={isAllSelected ? "Deselect All" : "Select All"}
        className={`w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200 border-2 ${
          isAllSelected 
            ? 'bg-gray-900 border-gray-700' 
            : 'bg-white border-gray-200/60 hover:bg-gray-50/80 hover:border-gray-200'
        }`}
      >
        <UsersIcon className={`w-6 h-6 ${isAllSelected ? 'text-white' : 'text-gray-600'}`} />
      </button>
      <div className="w-full px-4">
        <hr className="border-t border-gray-200/60 my-2"/>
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
                className={`w-12 h-12 rounded-full border-2 transition-all duration-200 object-cover shadow-sm ${
                  isSelected 
                    ? 'border-gray-600 opacity-100 ring-2 ring-gray-300/40' 
                    : 'border-transparent opacity-70 hover:opacity-100 hover:border-gray-300'
                }`}
              />
              {member.emoji && (
                <div className="absolute -bottom-1 -right-1 text-xs bg-white rounded-full w-5 h-5 flex items-center justify-center shadow-sm border border-slate-200">
                  {member.emoji}
                </div>
              )}
            </button>
            <div className="text-xs text-gray-500 mt-1 text-center opacity-0 group-hover:opacity-100 transition-opacity">
              {member.name.split(' ')[0]}
            </div>
          </div>
        )
      })}
      {isCollapsed && onToggleSidebar && (
        <div className="w-full px-4 mt-4">
          <hr className="border-t border-gray-200/60 my-2"/>
          <button
            onClick={onToggleSidebar}
            className="w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200 bg-white border border-gray-200/60 hover:bg-gray-50/80 hover:border-gray-300"
            title="Show chat"
          >
            <ChevronRightIcon className="w-6 h-6 text-gray-600" />
          </button>
        </div>
      )}
    </div>
  );
};

interface AgentMessage {
  id: string;
  from: string;
  to: string;
  content: string;
  timestamp: Date;
  type: 'decision' | 'notification' | 'coordination' | 'task_assignment';
  conversationId?: string;
}

const ChatPanel: React.FC<Pick<SidebarProps, 'events' | 'currentDate' | 'familyMembers' | 'onEventCreated' | 'onToggleSidebar' | 'onAgentActivity'> & {
  agentMessages?: AgentMessage[];
  onAgentMessageAdd?: (callback: (message: AgentMessage) => void) => void;
}> = ({ 
  events, 
  currentDate, 
  familyMembers, 
  onEventCreated,
  onToggleSidebar,
  agentMessages = [],
  onAgentMessageAdd,
  onAgentActivity
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [prompt, setPrompt] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isChecklistPanelOpen, setIsChecklistPanelOpen] = useState(false);
  const [showAgentConversations, setShowAgentConversations] = useState(true);
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Integrate agent messages from App component
  useEffect(() => {
    if (agentMessages && agentMessages.length > 0 && showAgentConversations) {
      const latestAgentMessage = agentMessages[agentMessages.length - 1];
      const messageExists = messages.some(msg => msg.id === latestAgentMessage.id);
      
      if (!messageExists) {
        setMessages(prev => [...prev, latestAgentMessage]);
      }
    }
  }, [agentMessages, showAgentConversations, messages]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading, agentMessages]);

  // Register callback for receiving agent messages
  useEffect(() => {
    if (onAgentMessageAdd) {
      const addAgentMessage = (agentMessage: AgentMessage) => {
        if (showAgentConversations) {
          const formattedMessage: ChatMessage = {
            id: `agent-${agentMessage.id}`,
            role: 'assistant',
            content: `🤖 **${agentMessage.from}** → **${agentMessage.to}**\n\n${agentMessage.content}`,
            timestamp: agentMessage.timestamp,
            agentType: agentMessage.type
          };
          setMessages(prev => [...prev, formattedMessage]);
        }
      };
      
      onAgentMessageAdd(addAgentMessage);
    }
  }, [onAgentMessageAdd, showAgentConversations]);

  const detectSchedulingRequest = (prompt: string): boolean => {
    const schedulingKeywords = [
      'schedule', 'plan', 'book', 'arrange', 'set up', 'organize',
      'meeting', 'appointment', 'event', 'activity', 'session',
      'tomorrow', 'today', 'next week', 'friday', 'saturday', 'sunday',
      'monday', 'tuesday', 'wednesday', 'thursday',
      'at', 'pm', 'am', 'o\'clock', 'time'
    ];
    
    return schedulingKeywords.some(keyword => 
      prompt.toLowerCase().includes(keyword.toLowerCase())
    );
  };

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

    // Log agent activity start
    if (onAgentActivity) {
      onAgentActivity(`🎯 Processing request: "${userPrompt}"`);
      onAgentActivity(`🔍 Analyzing family availability and preferences...`);
    }

    try {
      const allCalendars = familyMembers.map(member => ({
        owner: member.name,
        events: events
          .filter(e => e.ownerId === member.id)
          .map(e => ({ title: e.title, start: e.start.toISOString(), end: e.end.toISOString() })),
      }));

      const isSchedulingRequest = detectSchedulingRequest(userPrompt);
      
      if (onAgentActivity) {
        onAgentActivity(`📊 Consulting ${familyMembers.length} family agents...`);
        if (isSchedulingRequest) {
          onAgentActivity(`📅 Scheduling request detected - checking calendars...`);
        }
      }

      const result = await assignTask(userPrompt, allCalendars, currentDate);
      
      // Log the agent decision process and email confirmations
      if (onAgentActivity) {
        onAgentActivity(`🤖 Agent orchestrator decision complete`, result);
        
        // Log email confirmation status
        if (result.email_status === 'sent') {
          onAgentActivity(`📧 Email confirmations sent to ${result.email_notifications_sent || 'all'} family members`);
        } else if (result.email_status === 'error') {
          onAgentActivity(`⚠️ Email confirmations failed (event still scheduled)`);
        }
      }
      
      // Enhanced response for scheduling requests
      let responseContent = result.reasoning;
      if (isSchedulingRequest && result.assignedPerson && result.startTime && result.endTime) {
        responseContent += `\n\n📅 **Calendar Event Created:**\n• ${result.taskTitle}\n• ${result.assignedPerson}\n• ${new Date(result.startTime).toLocaleString()} - ${new Date(result.endTime).toLocaleString()}`;
        
        // Add email confirmation status to the response
        if (result.email_status === 'sent') {
          const emailCount = result.email_notifications_sent || 4;
          responseContent += `\n\n📧 **Email Confirmations Sent:**\n• ${emailCount} family members notified via AgentMail\n• Check your emails for detailed event information`;
        } else if (result.email_status === 'error') {
          responseContent += `\n\n⚠️ **Email Status:**\nEvent scheduled but email confirmations failed`;
        }
      }
      
      const assistantMessage: ChatMessage = { 
        id: `msg-${Date.now()}-ai`, 
        role: 'assistant', 
        content: responseContent,
        result: result,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, assistantMessage]);

      // Create calendar event for scheduling requests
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
          
          // Log calendar event creation
          if (onAgentActivity) {
            onAgentActivity(`📅 Calendar event created: "${result.taskTitle}" for ${result.assignedPerson}`);
            onAgentActivity(`⏰ Scheduled: ${new Date(result.startTime).toLocaleString()}`);
          }
          
          // Show success notification for scheduling
          if (isSchedulingRequest) {
            const scheduleConfirmation: ChatMessage = {
              id: `msg-${Date.now()}-confirm`,
              role: 'assistant',
              content: `✅ Event scheduled successfully! Check the calendar to see "${result.taskTitle}" for ${result.assignedPerson}.`,
              timestamp: new Date()
            };
            setTimeout(() => {
              setMessages(prev => [...prev, scheduleConfirmation]);
            }, 500);
          }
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
    <div className="flex-1 flex flex-col h-full bg-gray-50/60 text-gray-700">
      <div className="px-5 py-4.5 border-b border-gray-200/40">
        <div className="flex items-baseline justify-between">
          <h2 className="text-lg-precise font-semibold text-gray-900 flex items-baseline gap-3">
            <SparklesIcon className="w-5 h-5 text-gray-900 flex-shrink-0 relative top-0.5" />
            <span className="leading-none">Family Helper</span>
          </h2>
          <div className="flex items-center gap-1">
            <button
              onClick={() => setShowAgentConversations(!showAgentConversations)}
              className={`p-2 transition-colors rounded-lg hover:bg-gray-100/60 ${
                showAgentConversations ? 'text-blue-600' : 'text-gray-500 hover:text-gray-900'
              }`}
              title={showAgentConversations ? "Hide Agent Conversations" : "Show Agent Conversations"}
            >
              🤖
            </button>
            <button
              onClick={() => setIsChecklistPanelOpen(true)}
              className="p-2 text-gray-500 hover:text-gray-900 transition-colors rounded-lg hover:bg-gray-100/60"
              title="Generate Checklist"
            >
              <ChecklistIcon className="w-5 h-5" />
            </button>
            {onToggleSidebar && (
              <button
                onClick={onToggleSidebar}
                className="p-2 text-gray-500 hover:text-gray-900 transition-colors rounded-lg hover:bg-gray-100/60"
                title="Hide sidebar"
              >
                <ChevronLeftIcon className="w-5 h-5" />
              </button>
            )}
          </div>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto px-5 py-5 space-y-6 scrollbar-thin">
        {messages.length === 0 && !isLoading && (
          <div className="text-center text-gray-600 text-sm space-y-4 pt-1">
            <div className="text-2xl mb-4">👨‍👩‍👧‍👦</div>
            <p className="font-semibold text-base-precise text-gray-900 mb-3 leading-none">Hi Johnson Family!</p>
            <p className="text-sm-precise text-gray-600 mb-4">I'm here to help coordinate your family activities. Try asking:</p>
            <div 
              className="text-left bg-white p-3 rounded-lg border border-gray-200/40 hover:border-gray-200 transition-colors cursor-pointer"
              onClick={() => setPrompt("Who can pick up Alex from soccer practice?")}
            >
              <p className="text-sm-precise text-gray-700 italic">"Who can pick up Alex from soccer practice?"</p>
            </div>
            <div 
              className="text-left bg-white p-3 rounded-lg border border-gray-200/40 hover:border-gray-200 transition-colors cursor-pointer"
              onClick={() => setPrompt("Schedule family movie night for Friday at 7 PM")}
            >
              <p className="text-sm-precise text-gray-700 italic">"Schedule family movie night for Friday at 7 PM"</p>
            </div>
            <div 
              className="text-left bg-white p-3 rounded-lg border border-gray-200/40 hover:border-gray-200 transition-colors cursor-pointer"
              onClick={() => setPrompt("What's everyone doing this weekend?")}
            >
              <p className="text-sm-precise text-gray-700 italic">"What's everyone doing this weekend?"</p>
            </div>
          </div>
        )}
        {messages.map(msg => (
          <div key={msg.id} className={`flex items-start gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 border ${
                msg.agentType 
                  ? 'bg-blue-50 border-blue-200' 
                  : 'bg-white border-gray-200/40'
              }`}>
                {msg.agentType ? (
                  <span className="text-sm">🤖</span>
                ) : (
                  <SparklesIcon className="w-5 h-5 text-gray-900" />
                )}
              </div>
            )}
            <div className={`max-w-xs p-3 rounded-2xl ${
              msg.role === 'user' 
                ? 'bg-gray-900 text-white rounded-br-none' 
                : msg.agentType
                  ? 'bg-blue-50 text-blue-900 rounded-bl-none border border-blue-200'
                  : 'bg-white text-gray-700 rounded-bl-none border border-gray-200/40'
            }`}>
              <p className="whitespace-pre-wrap text-sm-precise">{msg.content}</p>
              {msg.agentType && (
                <div className="mt-2 pt-2 border-t border-blue-200 text-xs">
                  <div className="flex items-center gap-2 mb-2">
                    <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium ${
                      msg.agentType === 'task_assignment' ? 'bg-green-100 text-green-800' :
                      msg.agentType === 'decision' ? 'bg-yellow-100 text-yellow-800' :
                      msg.agentType === 'coordination' ? 'bg-blue-100 text-blue-800' :
                      'bg-gray-100 text-gray-800'
                    }`}>
                      {msg.agentType.replace('_', ' ')}
                    </span>
                    {msg.agentData?.conversation && (
                      <span className="text-gray-500">
                        {msg.agentData.conversation.participants.length} family members involved
                      </span>
                    )}
                  </div>
                  {msg.agentData?.conversation && (
                    <div className="bg-gray-50 p-2 rounded text-xs">
                      <div className="font-medium mb-2 flex items-center gap-1">
                        👨‍👩‍👧‍👦 Family Coordination
                      </div>
                      <div className="text-gray-600 mb-2">
                        <strong>Task:</strong> {msg.agentData.conversation.topic}
                      </div>
                      {msg.agentData.conversation.outcome && (
                        <div className="text-green-700 bg-green-50 p-1 rounded mb-2">
                          <strong>✅ Result:</strong> {msg.agentData.conversation.outcome}
                        </div>
                      )}
                      <div className="space-y-1">
                        <div className="text-gray-500 text-xs font-medium">Agent Conversation ({msg.agentData.conversation.messages.length} exchanges):</div>
                        {msg.agentData.conversation.messages.slice(0, 3).map((agentMsg: any, idx: number) => (
                          <div key={idx} className="flex items-start gap-1 text-xs">
                            <div className="flex-shrink-0 w-4 h-4 rounded-full bg-gray-300 flex items-center justify-center text-xs">
                              {agentMsg.from === 'Sarah (Mom)' ? '👩' : 
                               agentMsg.from === 'Mike (Dad)' ? '👨' :
                               agentMsg.from === 'Emma' ? '👧' :
                               agentMsg.from === 'Alex' ? '🧒' : '🤖'}
                            </div>
                            <div className="flex-1">
                              <div className="font-medium">{agentMsg.from}:</div>
                              <div className="text-gray-600">{agentMsg.content.substring(0, 80)}...</div>
                            </div>
                          </div>
                        ))}
                        {msg.agentData.conversation.messages.length > 3 && (
                          <div className="text-gray-400 text-xs pl-5">
                            ... and {msg.agentData.conversation.messages.length - 3} more exchanges
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              )}
              {msg.result?.assignedPerson && msg.result.startTime && msg.result.endTime && (
                <div className="mt-2 pt-2 border-t border-gray-200/40 text-xs space-y-0.5 text-gray-500">
                  <p><strong>Task:</strong> {msg.result.taskTitle}</p>
                  <p><strong>For:</strong> {msg.result.assignedPerson}</p>
                </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex items-start gap-3 justify-start">
            <div className="w-8 h-8 rounded-full bg-white flex items-center justify-center flex-shrink-0 border border-gray-200/40">
              <SparklesIcon className="w-5 h-5 text-gray-900" />
            </div>
            <div className="max-w-xs p-3 rounded-2xl bg-white text-gray-700 rounded-bl-none border border-gray-200/40">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse [animation-delay:-0.3s]"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse [animation-delay:-0.15s]"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse"></div>
              </div>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>
      <div className="p-5 bg-gray-50/60 border-t border-gray-200/40">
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
            className="w-full bg-white border border-gray-200/40 rounded-lg py-3 pl-4 pr-14 text-sm-precise text-gray-900 placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-400 focus:border-gray-400 resize-none transition-colors"
            rows={2}
            disabled={isLoading}
          />
          <div className="absolute right-3 top-3 flex items-center">
            <button 
              type="submit" 
              className="p-2 rounded-lg bg-gray-900 text-white hover:bg-gray-800 disabled:bg-gray-300 disabled:text-gray-500 transition-colors" 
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
  onToggleSidebar,
  agentMessages = [],
  onAgentActivity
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
           agentMessages={agentMessages}
           onAgentActivity={onAgentActivity}
        />
      </div>
    </aside>
  );
};