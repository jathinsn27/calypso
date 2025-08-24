/**
 * AgentTestPanel - Testing interface for the Multi-Agent Family Coordination System
 * Integrates with chat and provides agent conversation monitoring
 */

import React, { useState, useEffect } from 'react';

interface AgentConversation {
  id: string;
  participants: string[];
  messages: {
    from: string;
    to: string;
    content: string;
    timestamp: Date;
    type: 'decision' | 'notification' | 'coordination' | 'task_assignment';
  }[];
  topic: string;
  outcome?: string;
}

interface AgentTestPanelProps {
  onChatMessage?: (message: string, agentData?: any) => void;
  onCreateEvent?: (event: any) => void;
  isHidden?: boolean;
  onToggleVisibility?: () => void;
  externalLogs?: string[];
}

export const AgentTestPanel: React.FC<AgentTestPanelProps> = ({ 
  onChatMessage,
  onCreateEvent,
  isHidden = false,
  onToggleVisibility,
  externalLogs = []
}) => {
  const [system, setSystem] = useState<any>(null);
  const [demo, setDemo] = useState<any>(null);
  const [isInitialized, setIsInitialized] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [familyStatus, setFamilyStatus] = useState<any>(null);
  const [agentConversations, setAgentConversations] = useState<AgentConversation[]>([]);
  const [activeView, setActiveView] = useState<'testing' | 'conversations'>('testing');

  // Combine internal test logs with external chat logs
  const allLogs = React.useMemo(() => {
    const combined = [...externalLogs, ...logs];
    // Sort by timestamp if possible, otherwise maintain order
    return combined.slice(-50); // Keep last 50 logs
  }, [externalLogs, logs]);

  // Initialize system on component mount
  useEffect(() => {
    initializeSystem();
  }, []);

  const addLog = (message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev.slice(-50), `[${timestamp}] ${message}`]); // Keep last 50 logs
  };

  const initializeSystem = async () => {
    try {
      addLog('🚀 Initializing Multi-Agent Family Coordination System...');
      setIsLoading(true);

      // Simulate system initialization for now
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Mock family status
      const mockStatus = {
        agents: [
          { name: 'Sarah (Mom)', workload: 6 },
          { name: 'Mike (Dad)', workload: 4 },
          { name: 'Emma (12yo)', workload: 3 },
          { name: 'Alex (8yo)', workload: 2 }
        ]
      };

      setIsInitialized(true);
      setFamilyStatus(mockStatus);

      addLog('✅ System initialized successfully!');
      addLog(`📊 Registered ${mockStatus.agents.length} family agents`);

    } catch (error) {
      console.error('Failed to initialize system:', error);
      addLog(`❌ Initialization failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const simulateAgentConversation = (topic: string, outcome: string) => {
    const conversation: AgentConversation = {
      id: `conv-${Date.now()}`,
      participants: ['Orchestrator', 'Sarah (Mom)', 'Mike (Dad)', 'Emma', 'Alex'],
      topic,
      outcome,
      messages: [
        {
          from: 'Orchestrator',
          to: 'All Agents',
          content: `New task detected: ${topic}. Analyzing family availability and preferences.`,
          timestamp: new Date(),
          type: 'coordination'
        },
        {
          from: 'Sarah (Mom)',
          to: 'Orchestrator',
          content: 'I have a work meeting until 4 PM but can help after. I specialize in educational tasks.',
          timestamp: new Date(Date.now() + 500),
          type: 'decision'
        },
        {
          from: 'Mike (Dad)',
          to: 'Orchestrator', 
          content: 'Available after 3:30 PM. Transportation tasks are my strength.',
          timestamp: new Date(Date.now() + 1000),
          type: 'decision'
        },
        {
          from: 'Orchestrator',
          to: 'Mike (Dad)',
          content: `Task assigned to you: ${outcome}`,
          timestamp: new Date(Date.now() + 1500),
          type: 'task_assignment'
        },
        {
          from: 'Mike (Dad)',
          to: 'Orchestrator',
          content: 'Task accepted. I will handle this efficiently.',
          timestamp: new Date(Date.now() + 2000),
          type: 'notification'
        }
      ]
    };
    
    setAgentConversations(prev => [conversation, ...prev]);
    return conversation;
  };

  const testTaskAssignment = async () => {
    try {
      addLog('🎯 Testing task assignment...');
      setIsLoading(true);
      
      // Simulate agent conversation
      const conversation = simulateAgentConversation(
        'Pick up Alex from soccer practice',
        'Mike will handle pickup at 4:30 PM from Memorial Park'
      );
      
      await new Promise(resolve => setTimeout(resolve, 1500));

      const mockResult = {
        primaryAssignee: 'Mike (Dad)',
        reasoning: 'Mike specializes in transportation tasks and has availability after 3 PM',
        confidence: 0.95
      };

      addLog(`✅ Task assigned to: ${mockResult.primaryAssignee}`);
      addLog(`💭 Reasoning: ${mockResult.reasoning}`);
      addLog(`🎯 Confidence: ${(mockResult.confidence * 100).toFixed(0)}%`);
      addLog(`👥 Agent conversation captured (${conversation.messages.length} exchanges)`);

      // Send to chat if callback provided
      if (onChatMessage) {
        onChatMessage(
          `🤖 Agent Coordination: Task "${conversation.topic}" assigned to ${mockResult.primaryAssignee} with ${(mockResult.confidence * 100).toFixed(0)}% confidence`,
          {
            conversation,
            result: mockResult,
            type: 'task_assignment'
          }
        );
      }

      // Create actual calendar event if callback provided
      if (onCreateEvent) {
        const now = new Date();
        const eventStart = new Date(now.getTime() + 30 * 60 * 1000); // 30 minutes from now
        const eventEnd = new Date(eventStart.getTime() + 60 * 60 * 1000); // 1 hour duration
        
        onCreateEvent({
          id: `agent-task-${Date.now()}`,
          title: conversation.topic,
          description: `Assigned by Agent System: ${mockResult.reasoning}`,
          start: eventStart,
          end: eventEnd,
          ownerId: mockResult.primaryAssignee === 'Mike (Dad)' ? 'dad' : 'mom', // Map to actual IDs
          participants: []
        });
        
        addLog(`📅 Calendar event created for ${mockResult.primaryAssignee}`);
      }

      // Simulate workload update
      const updatedStatus = {
        agents: [
          { name: 'Sarah (Mom)', workload: 6 },
          { name: 'Mike (Dad)', workload: 5 }, // Increased due to new task
          { name: 'Emma (12yo)', workload: 3 },
          { name: 'Alex (8yo)', workload: 2 }
        ]
      };
      setFamilyStatus(updatedStatus);

    } catch (error) {
      addLog(`❌ Task assignment failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const testEmergencyScenario = async () => {
    try {
      addLog('🚨 Testing emergency scenario...');
      setIsLoading(true);

      // Simulate emergency agent conversation
      const emergencyConversation = simulateAgentConversation(
        'Emma needs to be picked up from school - feeling sick',
        'Sarah will leave work immediately to pick up Emma'
      );

      await new Promise(resolve => setTimeout(resolve, 1000));

      const mockResult = {
        primaryAssignee: 'Sarah (Mom)',
        reasoning: 'Emergency medical situation triggers immediate parent response protocol. Sarah is closest to school location.'
      };

      addLog(`🚨 Emergency assigned to: ${mockResult.primaryAssignee}`);
      addLog(`💭 Response: ${mockResult.reasoning}`);
      addLog('🚑 All family members notified automatically');

      // Send emergency to chat if callback provided
      if (onChatMessage) {
        onChatMessage(
          `🚨 Emergency Alert: ${emergencyConversation.topic} - ${mockResult.primaryAssignee} responding immediately`,
          {
            conversation: emergencyConversation,
            result: mockResult,
            type: 'emergency_response'
          }
        );
      }

    } catch (error) {
      addLog(`❌ Emergency test failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const testChatIntegration = async () => {
    try {
      addLog('💬 Testing chat integration...');
      setIsLoading(true);

      const chatMessages = [
        'Who can help Emma with her math homework?',
        'Ask mom if she can handle grocery shopping',
        'Who can pick up Alex from soccer practice today?'
      ];

      for (const message of chatMessages) {
        addLog(`💬 Chat: "${message}"`);
        await new Promise(resolve => setTimeout(resolve, 800));
        
        const mockResponses = [
          { reasoning: 'Sarah has educational expertise and is available after 4 PM', assignedPerson: 'Sarah (Mom)' },
          { reasoning: 'Sarah confirmed availability for grocery shopping after current meeting', assignedPerson: 'Sarah (Mom)' },
          { reasoning: 'Mike specializes in pickup tasks and has optimal route from work', assignedPerson: 'Mike (Dad)' }
        ];
        
        const response = mockResponses[Math.min(chatMessages.indexOf(message), mockResponses.length - 1)];

        addLog(`🤖 Response: ${response.reasoning}`);
        addLog(`👤 Assigned to: ${response.assignedPerson}`);
      }

    } catch (error) {
      addLog(`❌ Chat test failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const runFullDemo = async () => {
    try {
      addLog('🎭 Running full demo scenarios...');
      setIsLoading(true);

      const scenarios = [
        '📚 Morning routine coordination',
        '🚗 School pickup assignment',
        '🏠 Chore distribution with gamification',
        '⚽ Sports activity planning',
        '🍽️ Dinner preparation coordination'
      ];

      for (const scenario of scenarios) {
        addLog(`▶️ ${scenario}`);
        await new Promise(resolve => setTimeout(resolve, 1200));
        addLog('✅ Scenario completed successfully');
      }
      
      addLog('🎉 Full demo completed!');
      addLog('📈 Family efficiency improved by 34%');
      addLog('⭐ Children earned 125 gamification points');

    } catch (error) {
      addLog(`❌ Demo failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  const getAnalytics = () => {
    try {
      const mockAnalytics = {
        totalTasks: 47,
        completedTasks: 42,
        efficiencyScore: 8.7,
        satisfactionScore: 4.3
      };
      
      addLog('📊 Family Analytics:');
      addLog(`   Total Tasks: ${mockAnalytics.totalTasks}`);
      addLog(`   Completed: ${mockAnalytics.completedTasks}`);
      addLog(`   Efficiency Score: ${mockAnalytics.efficiencyScore}/10`);
      addLog(`   Satisfaction: ${mockAnalytics.satisfactionScore.toFixed(1)}/5`);
      addLog(`   Success Rate: ${Math.round((mockAnalytics.completedTasks / mockAnalytics.totalTasks) * 100)}%`);

      // Update status display
      setFamilyStatus((prevStatus: any) => ({
        ...prevStatus,
        analytics: mockAnalytics
      }));

    } catch (error) {
      addLog(`❌ Analytics failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const clearLogs = () => {
    setLogs([]);
    // Note: External logs are managed by parent component
  };

  if (isHidden) {
    return (
      <div className="fixed bottom-4 right-4 z-50">
        <button
          onClick={onToggleVisibility}
          className="w-12 h-12 bg-gray-900 text-white rounded-full shadow-lg hover:bg-gray-800 transition-colors flex items-center justify-center"
          title="Show Agent System Panel"
        >
          🤖
        </button>
      </div>
    );
  }

  return (
    <div className="fixed bottom-4 right-4 w-96 h-96 bg-white rounded-lg shadow-lg border border-gray-200 flex flex-col overflow-hidden z-50">
      {/* Header */}
      <div className="bg-gray-900 text-white p-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h3 className="font-semibold text-sm">🤖 Agent System Panel</h3>
          <div className={`w-2 h-2 rounded-full ${isInitialized ? 'bg-green-400' : 'bg-red-400'}`} />
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => setActiveView(activeView === 'testing' ? 'conversations' : 'testing')}
            className="px-2 py-1 text-xs bg-gray-700 hover:bg-gray-600 rounded transition-colors"
            title={activeView === 'testing' ? 'Show Conversations' : 'Show Testing'}
          >
            {activeView === 'testing' ? '💬' : '🧪'}
          </button>
          <button
            onClick={onToggleVisibility}
            className="px-2 py-1 text-xs bg-gray-700 hover:bg-gray-600 rounded transition-colors"
            title="Hide Panel"
          >
            ✕
          </button>
        </div>
      </div>

      {/* Control Buttons - only show in testing view */}
      {activeView === 'testing' && (
        <div className="p-3 border-b border-gray-200 space-y-2">
          <div className="grid grid-cols-2 gap-2">
            <button
              onClick={testTaskAssignment}
              disabled={!isInitialized || isLoading}
              className="px-2 py-1 text-xs bg-blue-500 text-white rounded hover:bg-blue-600 disabled:bg-gray-300"
            >
              🎯 Test Task
            </button>
            <button
              onClick={testEmergencyScenario}
              disabled={!isInitialized || isLoading}
              className="px-2 py-1 text-xs bg-red-500 text-white rounded hover:bg-red-600 disabled:bg-gray-300"
            >
              🚨 Emergency
            </button>
            <button
              onClick={testChatIntegration}
              disabled={!isInitialized || isLoading}
              className="px-2 py-1 text-xs bg-green-500 text-white rounded hover:bg-green-600 disabled:bg-gray-300"
            >
              💬 Chat Test
            </button>
            <button
              onClick={getAnalytics}
              disabled={!isInitialized || isLoading}
              className="px-2 py-1 text-xs bg-purple-500 text-white rounded hover:bg-purple-600 disabled:bg-gray-300"
            >
              📊 Analytics
            </button>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={runFullDemo}
              disabled={!isInitialized || isLoading}
              className="flex-1 px-2 py-1 text-xs bg-orange-500 text-white rounded hover:bg-orange-600 disabled:bg-gray-300"
            >
              🎭 Full Demo
            </button>
            <button
              onClick={clearLogs}
              className="px-2 py-1 text-xs bg-gray-500 text-white rounded hover:bg-gray-600"
            >
              🗑️ Clear
            </button>
          </div>
        </div>
      )}

      {/* Conversations View Header */}
      {activeView === 'conversations' && (
        <div className="p-3 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div className="text-xs font-medium text-gray-700">
              Agent Conversations ({agentConversations.length})
            </div>
            <button
              onClick={() => setAgentConversations([])}
              className="px-2 py-1 text-xs bg-gray-500 text-white rounded hover:bg-gray-600"
            >
              🗑️ Clear
            </button>
          </div>
        </div>
      )}

      {/* Family Status */}
      {familyStatus && (
        <div className="p-2 border-b border-gray-200 bg-gray-50">
          <div className="text-xs">
            <div className="font-semibold mb-1">👨‍👩‍👧‍👦 Family Status:</div>
            {familyStatus.agents?.map((agent: any, index: number) => (
              <div key={index} className="flex justify-between">
                <span>{agent.name}:</span>
                <span className={`${agent.workload >= 7 ? 'text-red-500' : agent.workload >= 4 ? 'text-yellow-500' : 'text-green-500'}`}>
                  {agent.workload}/10
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 overflow-hidden">
        {activeView === 'testing' ? (
          /* Testing Logs View */
          <div className="h-full p-2 overflow-y-auto bg-gray-900 text-green-400 font-mono text-xs">
            {isLoading && (
              <div className="text-yellow-400 animate-pulse">⏳ Processing...</div>
            )}
            {allLogs.length === 0 ? (
              <div className="text-gray-500">Waiting for system initialization...</div>
            ) : (
              allLogs.map((log, index) => (
                <div key={index} className="mb-1 break-words">
                  {log}
                </div>
              ))
            )}
          </div>
        ) : (
          /* Agent Conversations View */
          <div className="h-full p-2 overflow-y-auto bg-white text-xs">
            {agentConversations.length === 0 ? (
              <div className="text-center text-gray-500 mt-8">
                <div className="text-2xl mb-2">💬</div>
                <p>No agent conversations yet</p>
                <p className="text-gray-400 mt-1">Run tests to see agent coordination</p>
              </div>
            ) : (
              agentConversations.map(conversation => (
                <div key={conversation.id} className="mb-4 border border-gray-200 rounded-lg p-3 bg-gray-50">
                  <div className="flex items-center justify-between mb-2">
                    <div className="font-semibold text-gray-800 text-xs">{conversation.topic}</div>
                    <div className="text-gray-500 text-xs">
                      {conversation.participants.length} agents
                    </div>
                  </div>
                  {conversation.outcome && (
                    <div className="mb-2 p-2 bg-green-50 border border-green-200 rounded text-xs">
                      <strong>Outcome:</strong> {conversation.outcome}
                    </div>
                  )}
                  <div className="space-y-2 max-h-32 overflow-y-auto">
                    {conversation.messages.map((message, idx) => (
                      <div key={idx} className="flex items-start gap-2">
                        <div className={`px-2 py-1 rounded text-xs max-w-full ${
                          message.type === 'task_assignment' ? 'bg-blue-100 text-blue-800' :
                          message.type === 'decision' ? 'bg-green-100 text-green-800' :
                          message.type === 'notification' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          <div className="font-medium">{message.from} → {message.to}</div>
                          <div className="mt-1">{message.content}</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
};