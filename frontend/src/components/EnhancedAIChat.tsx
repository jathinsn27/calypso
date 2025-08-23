import React, { useState, useRef, useEffect } from 'react';
import { BotIcon, UserIcon, SendIcon, CalendarIcon, UsersIcon, CarIcon, ClockIcon, SparklesIcon } from './Icons';
import { assignTaskWithFamily } from '@/services/api';

interface Message {
  id: string;
  type: 'user' | 'ai';
  content: string;
  timestamp: Date;
  context?: {
    family_context?: boolean;
    coordination_suggestion?: boolean;
    calendar_reference?: boolean;
  };
  ai_response?: {
    assignedPerson?: string;
    taskTitle?: string;
    reasoning?: string;
    confidence_score?: number;
  };
}

interface Family {
  family_id: string;
  family_name: string;
  parents: Array<{
    name: string;
    work_schedule: string;
    pickup_preference: string;
    work_location: string;
  }>;
  children: Array<{
    name: string;
    age: number;
  }>;
}

interface EnhancedAIChatProps {
  currentFamily?: Family;
  calendars?: any[];
  onTaskAssignment?: (assignment: any) => void;
}

const EnhancedAIChat: React.FC<EnhancedAIChatProps> = ({
  currentFamily,
  calendars = [],
  onTaskAssignment
}) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Debug function to test API directly
  const testAPI = async () => {
    console.log('Testing API directly...');
    try {
      const response = await assignTaskWithFamily(
        "Who can pick up Max tomorrow at 3pm",
        "demo-family",
        [],
        new Date()
      );
      console.log('Direct API test successful:', response);
    } catch (error) {
      console.error('Direct API test failed:', error);
    }
  };

  // Debug function to test full message flow
  const testMessage = async () => {
    console.log('Testing full message flow...');
    
    // Add a test message directly
    const testUserMessage: Message = {
      id: `test-user-${Date.now()}`,
      type: 'user',
      content: "Who can pick up Max tomorrow at 3pm",
      timestamp: new Date()
    };
    setMessages(prev => [...prev, testUserMessage]);
    setIsLoading(true);
    
    try {
      console.log('Making API call...');
      const response = await assignTaskWithFamily(
        "Who can pick up Max tomorrow at 3pm",
        currentFamily?.family_id || 'demo-family',
        calendars,
        new Date()
      );
      console.log('API response received:', response);
      
      const testAiMessage: Message = {
        id: `test-ai-${Date.now()}`,
        type: 'ai',
        content: `🎯 **AI Recommendation**\n\n**Best Person:** ${response.assignedPerson}\n**Task:** ${response.taskTitle || 'Coordination task'}\n\n**Reasoning:** ${response.reasoning}\n\n**Confidence:** ${Math.round((response.confidence_score || 0) * 100)}%`,
        timestamp: new Date(),
        context: { family_context: true },
        ai_response: response
      };
      
      setMessages(prev => [...prev, testAiMessage]);
      console.log('Test message added successfully');
    } catch (error) {
      console.error('Test message failed:', error);
      const errorMessage: Message = {
        id: `test-error-${Date.now()}`,
        type: 'ai',
        content: `Error: ${JSON.stringify(error)}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    // Add welcome message with family context
    if (currentFamily && messages.length === 0) {
      const welcomeMessage: Message = {
        id: 'welcome-1',
        type: 'ai',
        content: `Hello! I'm your enhanced family coordination AI for ${currentFamily.family_name}. I can help you with:\n\n• Smart pickup assignments for ${currentFamily.children.map(c => c.name).join(', ')}\n• Calendar coordination and optimization\n• Activity scheduling and conflict resolution\n• Family logistics planning\n\nWhat can I help you coordinate today?`,
        timestamp: new Date(),
        context: { family_context: true }
      };
      setMessages([welcomeMessage]);
      console.log('AI Chat initialized for family:', currentFamily.family_name);
    }
  }, [currentFamily]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const generateFamilyContextPrompt = (userMessage: string) => {
    if (!currentFamily) return userMessage;

    const familyContext = `
Family Context:
- Family: ${currentFamily.family_name}
- Parents: ${currentFamily.parents.map(p => `${p.name} (${p.work_schedule} work, ${p.pickup_preference} pickup availability)`).join(', ')}
- Children: ${currentFamily.children.map(c => `${c.name} (${c.age} years old)`).join(', ')}

User Request: ${userMessage}

Please provide a family-aware response considering schedules, preferences, and coordination needs.`;

    return familyContext;
  };

  const detectMessageType = (message: string) => {
    const coordinationKeywords = ['pickup', 'drop off', 'coordinate', 'schedule', 'who should', 'assign'];
    const calendarKeywords = ['calendar', 'event', 'meeting', 'appointment', 'when', 'schedule'];
    
    const hasCoordination = coordinationKeywords.some(keyword => 
      message.toLowerCase().includes(keyword)
    );
    const hasCalendar = calendarKeywords.some(keyword => 
      message.toLowerCase().includes(keyword)
    );

    return {
      coordination_suggestion: hasCoordination,
      calendar_reference: hasCalendar,
      family_context: true
    };
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;
    
    console.log('Sending message:', inputValue);
    console.log('Current family:', currentFamily);

    const userMessage: Message = {
      id: `user-${Date.now()}`,
      type: 'user',
      content: inputValue,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Use enhanced prompt with family context
      const enhancedPrompt = generateFamilyContextPrompt(inputValue);
      const messageContext = detectMessageType(inputValue);
      
      console.log('Enhanced prompt:', enhancedPrompt);
      console.log('Family ID:', currentFamily?.family_id || 'demo-family');

      // Call the enhanced AI service with family context
      const aiResponse = await assignTaskWithFamily(
        enhancedPrompt,
        currentFamily?.family_id || 'demo-family',
        calendars,
        new Date()
      );
      
      console.log('AI Response:', aiResponse);

      let aiContent = aiResponse.reasoning || 'I\'ve analyzed your request and here\'s my recommendation.';
      
      // Add enhanced response details for coordination tasks
      if (aiResponse.assignedPerson) {
        aiContent = `🎯 **AI Recommendation**\n\n**Best Person:** ${aiResponse.assignedPerson}\n**Task:** ${aiResponse.taskTitle || 'Coordination task'}\n\n**Reasoning:** ${aiResponse.reasoning}\n\n**Confidence:** ${Math.round((aiResponse.confidence_score || 0) * 100)}%`;
        
        if (onTaskAssignment) {
          onTaskAssignment(aiResponse);
        }
      }

      const aiMessage: Message = {
        id: `ai-${Date.now()}`,
        type: 'ai',
        content: aiContent,
        timestamp: new Date(),
        context: messageContext,
        ai_response: aiResponse
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error: any) {
      console.error('AI Chat Error:', error);
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        type: 'ai',
        content: `I apologize, but I encountered an error processing your request: ${error?.message || error?.detail || JSON.stringify(error) || 'Unknown error'}. Please try again.`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const renderMessage = (message: Message) => {
    const isUser = message.type === 'user';
    const hasCoordination = message.context?.coordination_suggestion;
    const hasCalendar = message.context?.calendar_reference;
    const hasFamilyContext = message.context?.family_context;

    return (
      <div key={message.id} className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
        <div className={`flex max-w-xs lg:max-w-md ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
          <div className={`flex-shrink-0 h-8 w-8 rounded-full flex items-center justify-center ${isUser ? 'bg-blue-600 ml-2' : 'bg-gray-300 mr-2'}`}>
            {isUser ? <UserIcon className="h-4 w-4 text-white" /> : <BotIcon className="h-4 w-4 text-gray-600" />}
          </div>
          <div className={`rounded-lg px-4 py-2 ${isUser ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-800'}`}>
            {/* Context indicators */}
            {!isUser && (hasCoordination || hasCalendar || hasFamilyContext) && (
              <div className="flex items-center space-x-1 mb-2 text-xs">
                {hasFamilyContext && (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-purple-100 text-purple-800">
                    <UsersIcon className="w-3 h-3 mr-1" />
                    Family
                  </span>
                )}
                {hasCoordination && (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-green-100 text-green-800">
                    <CarIcon className="w-3 h-3 mr-1" />
                    Coordination
                  </span>
                )}
                {hasCalendar && (
                  <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-blue-100 text-blue-800">
                    <CalendarIcon className="w-3 h-3 mr-1" />
                    Calendar
                  </span>
                )}
              </div>
            )}
            
            <div className="whitespace-pre-wrap text-sm">{message.content}</div>
            
            {/* AI Response Details */}
            {!isUser && message.ai_response && (
              <div className="mt-2 pt-2 border-t border-gray-200">
                <div className="flex items-center justify-between text-xs text-gray-600">
                  <div className="flex items-center">
                    <SparklesIcon className="w-3 h-3 mr-1" />
                    <span>AI Enhanced</span>
                  </div>
                  {message.ai_response.confidence_score && (
                    <span>{Math.round(message.ai_response.confidence_score * 100)}% confident</span>
                  )}
                </div>
              </div>
            )}
            
            <div className="text-xs mt-2 opacity-70">
              {message.timestamp.toLocaleTimeString()}
            </div>
          </div>
        </div>
      </div>
    );
  };

  const suggestedPrompts = [
    "Who should pick up Max from soccer practice today?",
    "Can you coordinate Emma's piano lesson pickup?", 
    "What's the best schedule for family activities this week?",
    "Help me organize carpools for the kids' activities",
    "Test AI connection"
  ];

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 flex flex-col h-96">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-200 bg-gray-50 rounded-t-lg">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <BotIcon className="w-5 h-5 text-blue-600" />
            <h3 className="font-medium text-gray-900">Family AI Assistant</h3>
          </div>
          {currentFamily && (
            <div className="text-xs text-gray-500">
              {currentFamily.family_name}
            </div>
          )}
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && !currentFamily ? (
          <div className="text-center text-gray-500 py-8">
            <BotIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-sm">Set up your family profile to enable enhanced AI coordination features.</p>
          </div>
        ) : (
          <>
            {messages.map(renderMessage)}
            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-gray-100 rounded-lg px-4 py-2 max-w-xs">
                  <div className="flex items-center space-x-2">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    </div>
                    <span className="text-xs text-gray-500">AI thinking...</span>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Debug Test Buttons */}
      <div className="px-4 py-2 border-t border-gray-200 bg-red-50">
        <div className="flex gap-2">
          <button
            onClick={() => {
              console.log('Test API button clicked!');
              alert('API Test button clicked! Check console.');
              testAPI();
            }}
            className="text-xs px-2 py-1 bg-red-500 text-white rounded hover:bg-red-600"
          >
            🧪 Test API
          </button>
          <button
            onClick={() => {
              console.log('Test message button clicked!');
              testMessage();
            }}
            className="text-xs px-2 py-1 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            💬 Test Message
          </button>
        </div>
      </div>

      {/* Suggested Prompts */}
      {messages.length <= 1 && currentFamily && (
        <div className="px-4 py-2 border-t border-gray-200 bg-gray-50">
          <p className="text-xs text-gray-600 mb-2">Try asking:</p>
          <div className="flex flex-wrap gap-1">
            {suggestedPrompts.slice(0, 3).map((prompt, index) => (
              <button
                key={index}
                onClick={() => setInputValue(prompt)}
                className="text-xs px-2 py-1 bg-white border border-gray-200 rounded hover:bg-gray-50 text-gray-700 truncate max-w-32"
              >
                {prompt}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-gray-200">
        <div className="flex space-x-2">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={currentFamily ? "Ask about family coordination..." : "Set up family profile first..."}
            disabled={!currentFamily || isLoading}
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
          <button
            onClick={() => {
              console.log('Send button clicked with message:', inputValue);
              handleSendMessage();
            }}
            disabled={!inputValue.trim() || !currentFamily || isLoading}
            className="px-3 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <SendIcon className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default EnhancedAIChat;