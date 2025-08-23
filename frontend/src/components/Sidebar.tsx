import React, { useState, useCallback, useRef, useEffect } from 'react';
import type { CalendarEvent, FamilyMember, ChatMessage, AgentResponse } from '@/types';
import { UsersIcon, SparklesIcon, SendIcon, ChecklistIcon, ChevronLeftIcon, ChevronRightIcon } from '@/components/Icons';
import { ChecklistPanel } from '@/components/ChecklistPanel';
import { FAMILY_MEMBERS } from '@/constants';
import { assignTask } from '@/services/api';
import { CalypsoAudioWebSocket, AudioResponsePlayer } from '@/services/audioWebSocket';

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
          <button key={member.id} onClick={() => onMemberToggle(member.id)} title={member.name}>
            <img
              src={member.avatarUrl}
              alt={member.name}
              className={`w-12 h-12 rounded-full border-2 transition-all duration-200 object-cover shadow-md ${
                isSelected 
                  ? 'border-violet-400 opacity-100 ring-2 ring-violet-400/30' 
                  : 'border-transparent opacity-60 hover:opacity-100 hover:border-slate-500'
              }`}
            />
          </button>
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
  
  // Proactive Audio States
  const [isListening, setIsListening] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [audioError, setAudioError] = useState<string | null>(null);
  const [isProactiveMode, setIsProactiveMode] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  
  const chatEndRef = useRef<HTMLDivElement>(null);
  const audioWebSocket = useRef<CalypsoAudioWebSocket | null>(null);
  const audioPlayer = useRef<AudioResponsePlayer | null>(null);
  const isVoiceRequest = useRef<boolean>(false);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Initialize Calypso Proactive Audio
  useEffect(() => {
    // Initialize audio WebSocket and player
    audioWebSocket.current = new CalypsoAudioWebSocket();
    audioPlayer.current = new AudioResponsePlayer();

    // Setup event handlers
    audioWebSocket.current.onStatusChange = (listening, connected) => {
      setIsListening(listening);
      setIsConnected(connected);
      
      if (connected) {
        setAudioError(null);
        console.log('🔌 Connected to Calypso Audio Service');
      } else {
        console.log('🔌 Disconnected from Calypso Audio Service');
      }
    };

    audioWebSocket.current.onAudioResponse = async (audioData) => {
      console.log('🔊 Received Calypso audio response');
      if (audioPlayer.current) {
        await audioPlayer.current.playAudioResponse(audioData);
      }
    };

    audioWebSocket.current.onTextResponse = (text, voiceOriginated = false, messageData) => {
      console.log('💬 Calypso response:', text, 'voice_originated:', voiceOriginated);
      
      // Add response to chat
      const responseMessage: ChatMessage = {
        id: `msg-${Date.now()}-response`,
        role: 'assistant',
        content: text,
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, responseMessage]);
      
      // Check if we have Gemini TTS audio or need fallback
      if (voiceOriginated) {
        if (messageData?.has_audio) {
          console.log('🔊 Gemini TTS audio will be played when received');
        } else if (messageData?.tts_error) {
          console.warn('⚠️ Gemini TTS failed, using browser fallback:', messageData.tts_error);
          speakResponse(text);
        } else {
          console.log('🔊 Using browser TTS fallback');
          speakResponse(text);
        }
      } else {
        console.log('🔇 Text response - not speaking');
      }
    };

    audioWebSocket.current.onError = (error) => {
      console.error('❌ Calypso Audio Error:', error);
      setAudioError(error);
      setIsListening(false);
    };

    return () => {
      // Cleanup on component unmount
      if (audioWebSocket.current) {
        audioWebSocket.current.disconnect();
      }
      if (audioPlayer.current) {
        audioPlayer.current.disconnect();
      }
    };
  }, []);

  // Update family context when events or date changes
  useEffect(() => {
    if (audioWebSocket.current && isConnected) {
      const familyContext = {
        current_events: events.map(event => ({
          title: event.title,
          owner: familyMembers.find(m => m.id === event.ownerId)?.name || 'Unknown',
          start: event.start.toISOString(),
          end: event.end.toISOString()
        })),
        family_availability: familyMembers.reduce((acc, member) => {
          const memberEvents = events.filter(e => e.ownerId === member.id);
          acc[member.name] = memberEvents.length > 0 
            ? `Has ${memberEvents.length} event(s) scheduled`
            : 'Available';
          return acc;
        }, {} as Record<string, string>),
        current_date: currentDate.toISOString(),
        last_updated: new Date().toISOString()
      };

      audioWebSocket.current.updateFamilyContext(familyContext);
    }
  }, [events, currentDate, familyMembers, isConnected]);

  // Enhanced Text-to-Speech Function
  const speakResponse = useCallback((text: string) => {
    if (!('speechSynthesis' in window)) {
      console.error('❌ SpeechSynthesis not supported');
      return;
    }

    try {
      console.log('🔊 Preparing to speak:', text);
      
      // Cancel any ongoing speech
      window.speechSynthesis.cancel();

      // Wait for voices to be loaded
      const speakWithVoice = () => {
        const utterance = new SpeechSynthesisUtterance(text);
        
        // Configure speech parameters
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;
        
        // Try to use a high-quality voice if available
        const voices = window.speechSynthesis.getVoices();
        if (voices.length > 0) {
          // Prefer English voices
          const englishVoice = voices.find(voice => 
            voice.lang.startsWith('en') && voice.localService
          ) || voices.find(voice => voice.lang.startsWith('en')) || voices[0];
          
          utterance.voice = englishVoice;
          console.log('🔊 Using voice:', englishVoice.name, englishVoice.lang);
        }
        
        // Set up event handlers with enhanced logging
        utterance.onstart = () => {
          console.log('🔊 ✅ Started speaking:', text.substring(0, 50) + '...');
          setIsSpeaking(true);
        };
        
        utterance.onend = () => {
          console.log('🔊 ✅ Finished speaking response');
          setIsSpeaking(false);
        };
        
        utterance.onerror = (error) => {
          console.error('🔊 ❌ TTS Error:', error);
          console.error('🔊 Error details:', {
            error: error.error,
            message: error.message || 'Unknown TTS error'
          });
          setIsSpeaking(false);
        };

        // Speak the utterance
        console.log('🔊 Calling speechSynthesis.speak()...');
        window.speechSynthesis.speak(utterance);
        
        // Verify synthesis is working
        setTimeout(() => {
          if (window.speechSynthesis.speaking) {
            console.log('🔊 ✅ Speech synthesis confirmed active');
          } else {
            console.warn('🔊 ⚠️ Speech synthesis not active after 100ms');
          }
        }, 100);
      };

      // Handle voice loading
      const voices = window.speechSynthesis.getVoices();
      if (voices.length === 0) {
        console.log('🔊 Waiting for voices to load...');
        window.speechSynthesis.addEventListener('voiceschanged', () => {
          console.log('🔊 Voices loaded, attempting speech...');
          speakWithVoice();
        }, { once: true });
      } else {
        console.log('🔊 Voices available, speaking immediately...');
        speakWithVoice();
      }
      
    } catch (error) {
      console.error('❌ Failed to speak response:', error);
    }
  }, []);

  // Audio Control Functions
  const toggleProactiveMode = useCallback(async () => {
    if (!audioWebSocket.current) return;

    try {
      if (isProactiveMode) {
        // Stop proactive listening
        audioWebSocket.current.stopListening();
        await audioWebSocket.current.stopAudioService();
        setIsProactiveMode(false);
        console.log('🛑 Stopped Calypso proactive listening');
      } else {
        // Start proactive listening
        const serviceStarted = await audioWebSocket.current.startAudioService();
        if (serviceStarted) {
          const listeningStarted = await audioWebSocket.current.startListening();
          if (listeningStarted) {
            setIsProactiveMode(true);
            console.log('🎤 Started Calypso proactive listening');
          } else {
            setAudioError('Failed to start microphone access');
          }
        } else {
          setAudioError('Failed to start audio service');
        }
      }
    } catch (error) {
      console.error('❌ Error toggling proactive mode:', error);
      setAudioError('Failed to toggle proactive mode');
    }
  }, [isProactiveMode]);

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
            <span>Calypso Assistant</span>
          </h2>
          <div className="flex items-center gap-1">
            {/* Proactive Audio Toggle */}
            <button
              onClick={toggleProactiveMode}
              className={`p-2 transition-all duration-200 rounded-lg border ${
                isProactiveMode 
                  ? 'bg-green-600 border-green-500 text-white shadow-lg' 
                  : 'text-slate-400 hover:text-white border-slate-700 hover:bg-slate-800'
              }`}
              title={isProactiveMode ? "Stop Continuous Listening" : "Start Continuous Listening"}
              disabled={!isConnected}
            >
              <div className="relative">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M7 4a3 3 0 016 0v6a3 3 0 11-6 0V4z" />
                  <path d="M5.5 9.643a.75.75 0 00-1.5 0V10c0 3.06 2.29 5.585 5.25 5.954V17.5h-1.5a.75.75 0 000 1.5h4.5a.75.75 0 000-1.5h-1.5v-1.546A6.001 6.001 0 0016 10v-.357a.75.75 0 00-1.5 0V10a4.5 4.5 0 01-9 0v-.357z" />
                </svg>
                {isListening && (
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                )}
              </div>
            </button>
            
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
        
        {/* Audio Status Indicator */}
        {(isProactiveMode || audioError || !isConnected || isSpeaking) && (
          <div className="mt-3 flex items-center gap-2 text-sm">
            <div className={`w-2 h-2 rounded-full ${
              audioError ? 'bg-red-500' :
              !isConnected ? 'bg-yellow-500' :
              isSpeaking ? 'bg-blue-500 animate-pulse' :
              isListening ? 'bg-green-500 animate-pulse' :
              'bg-slate-500'
            }`}></div>
            <span className={`text-xs ${
              audioError ? 'text-red-400' :
              !isConnected ? 'text-yellow-400' :
              isSpeaking ? 'text-blue-400' :
              isListening ? 'text-green-400' :
              'text-slate-400'
            }`}>
              {audioError ? `Error: ${audioError}` :
               !isConnected ? 'Connecting to audio service...' :
               isSpeaking ? '🔊 Calypso is speaking...' :
               isListening ? 'Listening proactively for family scheduling...' :
               isProactiveMode ? 'Proactive mode active' :
               'Audio service ready'}
            </span>
            {audioError && (
              <button
                onClick={() => setAudioError(null)}
                className="text-xs text-slate-500 hover:text-slate-400 ml-2"
              >
                ×
              </button>
            )}
          </div>
        )}
      </div>
      <div className="flex-1 overflow-y-auto p-4 space-y-6 scrollbar-thin">
        {messages.length === 0 && !isLoading && (
          <div className="text-center text-slate-400 text-sm mt-8 space-y-3">
            <p className="font-semibold text-base mb-2 text-violet-300">Welcome to Calypso!</p>
            <p>Your proactive family AI assistant</p>
            
            {isProactiveMode ? (
              <div className="bg-green-900/20 border border-green-700/50 p-3 rounded-lg">
                <p className="text-green-400 font-medium">🎤 Listening continuously...</p>
                <p className="text-xs mt-1">I'll only respond when I hear family scheduling conversations</p>
              </div>
            ) : (
              <div className="bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
                <p className="text-violet-300 font-medium">Click the microphone to start continuous listening</p>
                <p className="text-xs mt-1">Or type a message below</p>
              </div>
            )}
            
            <p className="mt-4">Try saying or asking:</p>
            <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
              <p className="text-slate-300 italic">"Who can pick up Max tomorrow at 3pm?"</p>
            </div>
            <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
              <p className="text-slate-300 italic">"Schedule a family dinner for Saturday"</p>
            </div>
            <div className="text-left bg-slate-800/80 p-3 rounded-lg border border-slate-700/50">
              <p className="text-slate-300 italic">"Generate a checklist for grocery shopping"</p>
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