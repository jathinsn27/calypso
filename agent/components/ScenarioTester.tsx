"use client";

import { useState } from "react";

interface FamilyConfig {
  family_id: string;
  family_name: string;
  setup_date: string;
  parents: Array<{
    name: string;
    work_schedule: string;
    pickup_preference: string;
    work_location: string;
    availability_score: number;
  }>;
  children: Array<{
    name: string;
    age: number;
    activities: Array<{
      name: string;
      day: string;
      time: string;
      location: string;
      duration: string;
      cancellation_probability: number;
      emergency_contact: string;
    }>;
    preferred_pickup_parent: string | null;
    special_needs: string | null;
    emergency_contact: string;
  }>;
  preferences: {
    coordination_time_limit: number;
    prefer_child_preferences: boolean;
    optimize_travel_time: boolean;
    emergency_response_time: number;
  };
  progressive_scenarios: Record<string, any>;
}

interface ScenarioTesterProps {
  familyConfig: FamilyConfig;
}

export function ScenarioTester({ familyConfig }: ScenarioTesterProps) {
  const [activeTab, setActiveTab] = useState<"overview" | "scenarios" | "testing" | "results">("overview");
  const [selectedScenario, setSelectedScenario] = useState<string>("");
  const [testResults, setTestResults] = useState<any[]>([]);

  // Get progressive scenarios from family config
  const progressiveScenarios = Object.entries(familyConfig.progressive_scenarios).map(([key, scenario]) => ({
    id: key,
    ...scenario
  }));

  // Mock test results
  const mockTestResults = [
    {
      id: 1,
      scenario: "Single Activity Cancellation",
      status: "passed",
      executionTime: 2.3,
      complexity: "Basic",
      week: "1-2",
      result: "Successfully coordinated pickup between parents",
      details: {
        child: familyConfig.children[0]?.name || "Child",
        activity: "Soccer Practice",
        assignedParent: familyConfig.parents[0]?.name || "Parent",
        coordinationTime: "2.3 minutes",
        efficiency: "85%"
      }
    },
    {
      id: 2,
      scenario: "Multiple Children Coordination",
      status: "passed",
      executionTime: 4.1,
      complexity: "Moderate",
      week: "3-4",
      result: "Optimized route for multiple pickups",
      details: {
        children: [familyConfig.children[0]?.name || "Child", familyConfig.children[1]?.name || "Child"],
        activities: ["Soccer", "Piano"],
        routeOptimization: "15 minutes saved",
        coordinationTime: "4.1 minutes",
        efficiency: "78%"
      }
    }
  ];

  const renderOverview = () => (
    <div className="space-y-6">
      {/* Progressive Development Overview */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold text-gray-900">Progressive Development Path</h3>
          <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
            Week 1-6 Plan
          </span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {progressiveScenarios.map((scenario) => (
            <div key={scenario.id} className="border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <h4 className="font-medium text-gray-900">{scenario.name}</h4>
                <span className={`px-2 py-1 text-xs rounded-full ${
                  scenario.complexity === "Basic" ? "bg-green-100 text-green-800" :
                  scenario.complexity === "Moderate" ? "bg-yellow-100 text-yellow-800" :
                  "bg-red-100 text-red-800"
                }`}>
                  {scenario.complexity}
                </span>
              </div>
              
              <p className="text-sm text-gray-600 mb-3">{scenario.description}</p>
              
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-500">Week {scenario.week}</span>
                <span className="text-gray-700 font-medium">{scenario.setup.type}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Testing Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-blue-600 mb-2">
            {progressiveScenarios.length}
          </div>
          <div className="text-sm text-gray-600">Total Scenarios</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-green-600 mb-2">
            {mockTestResults.filter(r => r.status === "passed").length}
          </div>
          <div className="text-sm text-gray-600">Passed Tests</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-orange-600 mb-2">
            {mockTestResults.reduce((sum, r) => sum + r.executionTime, 0).toFixed(1)}s
          </div>
          <div className="text-sm text-gray-600">Total Execution Time</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-purple-600 mb-2">
            {Math.round(mockTestResults.reduce((sum, r) => sum + parseFloat(r.details.efficiency), 0) / mockTestResults.length)}%
          </div>
          <div className="text-sm text-gray-600">Avg Efficiency</div>
        </div>
      </div>

      {/* Development Timeline */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Development Timeline</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {progressiveScenarios.map((scenario, index) => (
              <div key={scenario.id} className="flex items-center space-x-4">
                <div className="flex-shrink-0">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-medium ${
                    index === 0 ? "bg-green-500" :
                    index === 1 ? "bg-yellow-500" :
                    "bg-gray-300"
                  }`}>
                    {index + 1}
                  </div>
                </div>
                
                <div className="flex-1">
                  <h4 className="font-medium text-gray-900">{scenario.name}</h4>
                  <p className="text-sm text-gray-600">Week {scenario.week} • {scenario.complexity} complexity</p>
                </div>
                
                <div className="flex-shrink-0">
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    index === 0 ? "bg-green-100 text-green-800" :
                    index === 1 ? "bg-yellow-100 text-yellow-800" :
                    "bg-gray-100 text-gray-800"
                  }`}>
                    {index === 0 ? "Completed" : index === 1 ? "In Progress" : "Planned"}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const renderScenarios = () => (
    <div className="space-y-6">
      {/* Scenario Details */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Scenario Details</h3>
        </div>
        <div className="p-6">
          <div className="space-y-6">
            {progressiveScenarios.map((scenario) => (
              <div key={scenario.id} className="border border-gray-200 rounded-lg p-6">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="text-xl font-semibold text-gray-900">{scenario.name}</h4>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      scenario.complexity === "Basic" ? "bg-green-100 text-green-800" :
                      scenario.complexity === "Moderate" ? "bg-yellow-100 text-yellow-800" :
                      "bg-red-100 text-red-800"
                    }`}>
                      {scenario.complexity}
                    </span>
                    <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">
                      Week {scenario.week}
                    </span>
                  </div>
                </div>
                
                <p className="text-gray-700 mb-4">{scenario.description}</p>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h5 className="font-medium text-gray-900 mb-2">Setup Configuration</h5>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Type:</span>
                        <span className="text-gray-900">{scenario.setup.type}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Crisis Type:</span>
                        <span className="text-gray-900">{scenario.setup.crisis_type}</span>
                      </div>
                      {scenario.setup.child_index !== undefined && (
                        <div className="flex justify-between">
                          <span className="text-gray-600">Child Index:</span>
                          <span className="text-gray-900">{scenario.setup.child_index}</span>
                        </div>
                      )}
                      {scenario.setup.children_involved && (
                        <div className="flex justify-between">
                          <span className="text-gray-600">Children:</span>
                          <span className="text-gray-900">{scenario.setup.children_involved.join(", ")}</span>
                        </div>
                      )}
                    </div>
                  </div>
                  
                  <div>
                    <h5 className="font-medium text-gray-900 mb-2">Expected Outcomes</h5>
                    <ul className="text-sm text-gray-700 space-y-1">
                      <li>• Successful parent coordination</li>
                      <li>• Optimal pickup assignment</li>
                      <li>• Efficient communication</li>
                      <li>• Crisis resolution</li>
                    </ul>
                  </div>
                </div>
                
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <div className="flex space-x-3">
                    <button 
                      onClick={() => setSelectedScenario(scenario.id)}
                      className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
                    >
                      🧪 Test This Scenario
                    </button>
                    <button className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors">
                      📊 View Analytics
                    </button>
                    <button className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors">
                      📝 Edit Configuration
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const renderTesting = () => (
    <div className="space-y-6">
      {/* Test Configuration */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Test Configuration</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Scenario to Test
              </label>
              <select
                value={selectedScenario}
                onChange={(e) => setSelectedScenario(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
              >
                <option value="">Choose a scenario</option>
                {progressiveScenarios.map((scenario) => (
                  <option key={scenario.id} value={scenario.id}>
                    {scenario.name} (Week {scenario.week})
                  </option>
                ))}
              </select>
            </div>
            
            {selectedScenario && (
              <div className="space-y-4">
                <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                  <h4 className="font-medium text-blue-800 mb-2">Selected Scenario</h4>
                  <p className="text-blue-700 text-sm">
                    {progressiveScenarios.find(s => s.id === selectedScenario)?.name} - 
                    {progressiveScenarios.find(s => s.id === selectedScenario)?.description}
                  </p>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Test Mode
                    </label>
                    <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900">
                      <option value="simulation">Simulation Mode</option>
                      <option value="live">Live Testing</option>
                      <option value="stress">Stress Testing</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Execution Speed
                    </label>
                    <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900">
                      <option value="normal">Normal Speed</option>
                      <option value="fast">Fast Forward</option>
                      <option value="step">Step by Step</option>
                    </select>
                  </div>
                </div>
                
                <div className="flex space-x-3">
                  <button className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium">
                    🚀 Start Test
                  </button>
                  <button className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium">
                    📋 Run All Scenarios
                  </button>
                  <button className="px-6 py-3 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors">
                    ⚙️ Advanced Settings
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Test Progress */}
      {selectedScenario && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-medium text-gray-900">Test Progress</h3>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-700">Test Status</span>
                <span className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded text-xs">
                  Ready to Start
                </span>
              </div>
              
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div className="bg-blue-600 h-2 rounded-full" style={{ width: "0%" }}></div>
              </div>
              
              <div className="text-center text-sm text-gray-500">
                Click "Start Test" to begin scenario execution
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );

  const renderResults = () => (
    <div className="space-y-6">
      {/* Test Results Summary */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Test Results Summary</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
            <div className="text-center">
              <div className="text-3xl font-bold text-green-600 mb-2">
                {mockTestResults.filter(r => r.status === "passed").length}
              </div>
              <div className="text-sm text-gray-600">Passed Tests</div>
            </div>
            
            <div className="text-center">
              <div className="text-3xl font-bold text-red-600 mb-2">
                {mockTestResults.filter(r => r.status === "failed").length}
              </div>
              <div className="text-sm text-gray-600">Failed Tests</div>
            </div>
            
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600 mb-2">
                {mockTestResults.reduce((sum, r) => sum + r.executionTime, 0).toFixed(1)}s
              </div>
              <div className="text-sm text-gray-600">Total Time</div>
            </div>
          </div>
        </div>
      </div>

      {/* Detailed Results */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Detailed Test Results</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {mockTestResults.map((result) => (
              <div key={result.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <span className={`w-3 h-3 rounded-full ${
                      result.status === "passed" ? "bg-green-500" : "bg-red-500"
                    }`}></span>
                    <h4 className="font-medium text-gray-900">{result.scenario}</h4>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 rounded text-xs ${
                      result.status === "passed" 
                        ? "bg-green-100 text-green-800" 
                        : "bg-red-100 text-red-800"
                    }`}>
                      {result.status}
                    </span>
                    <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">
                      {result.complexity}
                    </span>
                  </div>
                </div>
                
                <p className="text-gray-700 mb-3">{result.result}</p>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  <div>
                    <h5 className="font-medium text-gray-900 mb-2">Execution Details</h5>
                    <div className="space-y-1 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Execution Time:</span>
                        <span className="text-gray-900">{result.executionTime} seconds</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Week:</span>
                        <span className="text-gray-900">{result.week}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Efficiency:</span>
                        <span className="text-gray-900">{result.details.efficiency}</span>
                      </div>
                    </div>
                  </div>
                  
                  <div>
                    <h5 className="font-medium text-gray-900 mb-2">Scenario Details</h5>
                    <div className="space-y-1 text-sm">
                      {Object.entries(result.details).map(([key, value]) => (
                        <div key={key} className="flex justify-between">
                          <span className="text-gray-600">{key.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase())}:</span>
                          <span className="text-gray-900">{String(value)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
                
                <div className="flex space-x-3">
                  <button className="px-3 py-1 bg-blue-100 text-blue-700 rounded text-sm hover:bg-blue-200 transition-colors">
                    📊 View Logs
                  </button>
                  <button className="px-3 py-1 bg-green-100 text-green-700 rounded text-sm hover:bg-green-200 transition-colors">
                    🔄 Re-run Test
                  </button>
                  <button className="px-3 py-1 bg-gray-100 text-gray-700 rounded text-sm hover:bg-gray-200 transition-colors">
                    📝 Export Results
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Performance Metrics */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Performance Metrics</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Execution Time by Complexity</h4>
              <div className="space-y-3">
                {["Basic", "Moderate", "Complex"].map((complexity) => {
                  const avgTime = mockTestResults
                    .filter(r => r.complexity === complexity)
                    .reduce((sum, r) => sum + r.executionTime, 0) / 
                    mockTestResults.filter(r => r.complexity === complexity).length || 0;
                  
                  return (
                    <div key={complexity} className="flex items-center justify-between">
                      <span className="text-sm text-gray-600">{complexity}</span>
                      <div className="flex items-center space-x-2">
                        <div className="w-20 bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-blue-500 h-2 rounded-full" 
                            style={{ width: `${Math.min((avgTime / 5) * 100, 100)}%` }}
                          ></div>
                        </div>
                        <span className="text-sm font-medium text-gray-900">{avgTime.toFixed(1)}s</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
            
            <div>
              <h4 className="font-medium text-gray-900 mb-3">Success Rate by Week</h4>
              <div className="space-y-3">
                {["1-2", "3-4", "5-6"].map((week) => {
                  const successRate = mockTestResults
                    .filter(r => r.week === week)
                    .reduce((sum, r) => sum + (r.status === "passed" ? 1 : 0), 0) / 
                    mockTestResults.filter(r => r.week === week).length || 0;
                  
                  return (
                    <div key={week} className="flex items-center justify-between">
                      <span className="text-sm text-gray-600">Week {week}</span>
                      <div className="flex items-center space-x-2">
                        <div className="w-20 bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-green-500 h-2 rounded-full" 
                            style={{ width: `${successRate * 100}%` }}
                          ></div>
                        </div>
                        <span className="text-sm font-medium text-gray-900">{Math.round(successRate * 100)}%</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Scenario Testing</h1>
            <p className="text-gray-600">Progressive development testing and validation</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">Family</p>
            <p className="text-sm font-medium text-gray-900">{familyConfig.family_name}</p>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6">
            {[
              { key: "overview", label: "Overview", icon: "📊" },
              { key: "scenarios", label: "Scenarios", icon: "📋" },
              { key: "testing", label: "Testing", icon: "🧪" },
              { key: "results", label: "Results", icon: "📈" }
            ].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key as any)}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === tab.key
                    ? "border-indigo-500 text-indigo-600"
                    : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
                }`}
              >
                <span className="mr-2">{tab.icon}</span>
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Content */}
      {activeTab === "overview" && renderOverview()}
      {activeTab === "scenarios" && renderScenarios()}
      {activeTab === "testing" && renderTesting()}
      {activeTab === "results" && renderResults()}
    </div>
  );
}
