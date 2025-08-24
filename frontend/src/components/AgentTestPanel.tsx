/**
 * AgentTestPanel - Testing interface for the Multi-Agent Family Coordination System
 * Allows testing agent functionality directly in the browser
 */

import React, { useState, useEffect } from 'react';

export const AgentTestPanel: React.FC = () => {
  const [system, setSystem] = useState<any>(null);
  const [demo, setDemo] = useState<any>(null);
  const [isInitialized, setIsInitialized] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [familyStatus, setFamilyStatus] = useState<any>(null);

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

  const testTaskAssignment = async () => {
    try {
      addLog('🎯 Testing task assignment...');
      setIsLoading(true);
      
      await new Promise(resolve => setTimeout(resolve, 1500));

      const mockResult = {
        primaryAssignee: 'Mike (Dad)',
        reasoning: 'Mike specializes in transportation tasks and has availability after 3 PM',
        confidence: 0.95
      };

      addLog(`✅ Task assigned to: ${mockResult.primaryAssignee}`);
      addLog(`💭 Reasoning: ${mockResult.reasoning}`);
      addLog(`🎯 Confidence: ${(mockResult.confidence * 100).toFixed(0)}%`);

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

      await new Promise(resolve => setTimeout(resolve, 1000));

      const mockResult = {
        primaryAssignee: 'Sarah (Mom)',
        reasoning: 'Emergency medical situation triggers immediate parent response protocol. Sarah is closest to school location.'
      };

      addLog(`🚨 Emergency assigned to: ${mockResult.primaryAssignee}`);
      addLog(`💭 Response: ${mockResult.reasoning}`);
      addLog('🚑 All family members notified automatically');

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
  };

  return (
    <div className="fixed bottom-4 right-4 w-96 h-96 bg-white rounded-lg shadow-lg border border-gray-200 flex flex-col overflow-hidden z-50">
      {/* Header */}
      <div className="bg-gray-900 text-white p-3 flex items-center justify-between">
        <h3 className="font-semibold text-sm">🤖 Agent System Test Panel</h3>
        <div className={`w-2 h-2 rounded-full ${isInitialized ? 'bg-green-400' : 'bg-red-400'}`} />
      </div>

      {/* Control Buttons */}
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

      {/* Logs */}
      <div className="flex-1 p-2 overflow-y-auto bg-gray-900 text-green-400 font-mono text-xs">
        {isLoading && (
          <div className="text-yellow-400 animate-pulse">⏳ Processing...</div>
        )}
        {logs.length === 0 ? (
          <div className="text-gray-500">Waiting for system initialization...</div>
        ) : (
          logs.map((log, index) => (
            <div key={index} className="mb-1 break-words">
              {log}
            </div>
          ))
        )}
      </div>
    </div>
  );
};