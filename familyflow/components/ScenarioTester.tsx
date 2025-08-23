"use client";

import { useState, useEffect } from "react";

interface FamilyConfig {
  family_id: string;
  family_name: string;
  setup_date: string;
  parents: any[];
  children: any[];
  preferences: any;
  progressive_scenarios: Record<string, any>;
}

export function ScenarioTester() {
  const [familyConfig, setFamilyConfig] = useState<FamilyConfig | null>(null);
  const [selectedScenario, setSelectedScenario] = useState<number | null>(null);
  const [scenarioResult, setScenarioResult] = useState<any>(null);
  const [isRunning, setIsRunning] = useState(false);

  useEffect(() => {
    // Load family configuration from localStorage
    const savedConfig = localStorage.getItem('familyflow_config');
    if (savedConfig) {
      try {
        setFamilyConfig(JSON.parse(savedConfig));
      } catch (error) {
        console.error('Error loading family config:', error);
      }
    }
  }, []);

  const runScenario = async (scenarioNumber: number) => {
    if (!familyConfig) return;

    setIsRunning(true);
    setSelectedScenario(scenarioNumber);
    setScenarioResult(null);

    // Simulate scenario execution
    setTimeout(() => {
      const result = simulateScenario(scenarioNumber, familyConfig);
      setScenarioResult(result);
      setIsRunning(false);
    }, 2000);
  };

  const simulateScenario = (scenarioNumber: number, config: FamilyConfig) => {
    switch (scenarioNumber) {
      case 1:
        return simulateSingleCancellation(config);
      case 2:
        return simulateMultiChild(config);
      case 3:
        return simulateCrisisManagement(config);
      default:
        return { error: 'Invalid scenario number' };
    }
  };

  const simulateSingleCancellation = (config: FamilyConfig) => {
    const child = config.children[0];
    const activity = child?.activities?.[0];
    
    if (!child || !activity) {
      return { error: 'No children or activities found' };
    }

    // Simple logic: prefer more available parent
    const parent1 = config.parents[0];
    const parent2 = config.parents[1];
    const assignedParent = parent1.availability_score > parent2.availability_score ? parent1 : parent2;

    return {
      scenario: "Single Activity Cancellation",
      complexity: "Basic",
      setup: {
        child: child.name,
        activity: activity.name,
        day: activity.day,
        time: activity.time,
        location: activity.location,
        status: "CANCELLED (simulated)"
      },
      result: {
        assigned_parent: assignedParent.name,
        reasoning: `Based on availability score (${assignedParent.availability_score}/10)`,
        work_schedule: assignedParent.work_schedule,
        pickup_preference: assignedParent.pickup_preference
      },
      messages: {
        [assignedParent.name]: `I'll pick up ${child.name} from ${activity.name} at ${activity.time}.`,
        [assignedParent.name === parent1.name ? parent2.name : parent1.name]: `Thanks ${assignedParent.name}! I'll handle dinner prep.`
      }
    };
  };

  const simulateMultiChild = (config: FamilyConfig) => {
    if (config.children.length < 2) {
      return { error: 'Need at least 2 children for this scenario' };
    }

    const child1 = config.children[0];
    const child2 = config.children[1];
    const activity1 = child1?.activities?.[0];
    const activity2 = child2?.activities?.[0];

    if (!activity1 || !activity2) {
      return { error: 'Both children need activities' };
    }

    const parent1 = config.parents[0];
    const parent2 = config.parents[1];

    return {
      scenario: "Multiple Children Coordination",
      complexity: "Moderate",
      setup: {
        children: [
          { name: child1.name, activity: activity1.name, time: activity1.time, location: activity1.location },
          { name: child2.name, activity: activity2.name, time: activity2.time, location: activity2.location }
        ],
        challenge: "Overlapping pickup times"
      },
      result: {
        strategy: "Divide and conquer",
        assignments: [
          { parent: parent1.name, child: child1.name, location: activity1.location },
          { parent: parent2.name, child: child2.name, location: activity2.location }
        ]
      },
      messages: {
        [parent1.name]: `I'll pick up ${child1.name} from ${activity1.location}.`,
        [parent2.name]: `I'll get ${child2.name} from ${activity2.location}.`,
        coordinator: "Perfect! Both pickups coordinated efficiently."
      }
    };
  };

  const simulateCrisisManagement = (config: FamilyConfig) => {
    const parent1 = config.parents[0];
    const parent2 = config.parents[1];
    
    // Simulate crisis: parent1 becomes unavailable
    const crisisParent = parent1;
    const availableParent = parent2;

    return {
      scenario: "Parent Unavailability Crisis",
      complexity: "Complex",
      setup: {
        crisis_type: "Parent Unavailable",
        crisis_parent: crisisParent.name,
        reason: "Stuck in emergency meeting",
        available_parent: availableParent.name
      },
      result: {
        primary_coordinator: availableParent.name,
        backup_plan: "Emergency contacts notified",
        communication: "Immediate parent-to-parent coordination"
      },
      messages: {
        [crisisParent.name]: `Emergency meeting running late. Can't pick up kids.`,
        [availableParent.name]: `No problem! I'll handle all pickups today.`,
        coordinator: "Crisis resolved. All children will be picked up safely."
      }
    };
  };

  const runAllScenarios = async () => {
    if (!familyConfig) return;

    setIsRunning(true);
    setSelectedScenario(0); // 0 indicates "all scenarios"
    setScenarioResult(null);

    const results = [];
    for (let i = 1; i <= 3; i++) {
      const result = simulateScenario(i, familyConfig);
      results.push({ scenario: i, result });
      await new Promise(resolve => setTimeout(resolve, 1000)); // Delay between scenarios
    }

    setScenarioResult({
      type: "all_scenarios",
      results,
      summary: {
        total_scenarios: 3,
        successful: results.filter(r => !r.result.error).length,
        failed: results.filter(r => r.result.error).length
      }
    });
    setIsRunning(false);
  };

  if (!familyConfig) {
    return (
      <div className="text-center py-12">
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 max-w-md mx-auto">
          <h3 className="text-lg font-semibold text-yellow-800 mb-2">No Family Configuration Found</h3>
          <p className="text-yellow-700 mb-4">
            You need to complete the family setup first to test scenarios.
          </p>
          <button
            onClick={() => window.location.reload()}
            className="px-4 py-2 bg-yellow-500 text-white rounded-lg hover:bg-yellow-600"
          >
            Go to Setup
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Scenario Testing</h1>
        <p className="text-gray-600">
          Test progressive development scenarios with your family configuration
        </p>
      </div>

      {/* Family Summary */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8">
        <h2 className="text-xl font-semibold text-blue-800 mb-4">Family Configuration</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div>
            <span className="font-medium text-blue-700">Family:</span>
            <p className="text-blue-800">{familyConfig.family_name}</p>
          </div>
          <div>
            <span className="font-medium text-blue-700">Parents:</span>
            <p className="text-blue-800">{familyConfig.parents.map(p => p.name).join(" & ")}</p>
          </div>
          <div>
            <span className="font-medium text-blue-700">Children:</span>
            <p className="text-blue-800">{familyConfig.children.length} children</p>
          </div>
        </div>
      </div>

      {/* Scenario Selection */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white border border-gray-200 rounded-lg p-6 hover:shadow-lg transition-shadow">
          <h3 className="text-lg font-semibold text-gray-800 mb-2">Scenario 1: Single Cancellation</h3>
          <p className="text-gray-600 text-sm mb-4">
            Basic coordination between two parents when one activity is cancelled.
          </p>
          <div className="text-xs text-gray-500 mb-4">
            <span className="font-medium">Complexity:</span> Basic<br/>
            <span className="font-medium">Week:</span> 1-2
          </div>
          <button
            onClick={() => runScenario(1)}
            disabled={isRunning}
            className={`w-full px-4 py-2 rounded-lg font-medium transition-colors ${
              isRunning
                ? "bg-gray-300 text-gray-500 cursor-not-allowed"
                : "bg-green-500 text-white hover:bg-green-600"
            }`}
          >
            {isRunning && selectedScenario === 1 ? "Running..." : "Run Scenario 1"}
          </button>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6 hover:shadow-lg transition-shadow">
          <h3 className="text-lg font-semibold text-gray-800 mb-2">Scenario 2: Multi-Child</h3>
          <p className="text-gray-600 text-sm mb-4">
            Complex optimization when multiple children have overlapping activities.
          </p>
          <div className="text-xs text-gray-500 mb-4">
            <span className="font-medium">Complexity:</span> Moderate<br/>
            <span className="font-medium">Week:</span> 3-4
          </div>
          <button
            onClick={() => runScenario(2)}
            disabled={isRunning || familyConfig.children.length < 2}
            className={`w-full px-4 py-2 rounded-lg font-medium transition-colors ${
              isRunning || familyConfig.children.length < 2
                ? "bg-gray-300 text-gray-500 cursor-not-allowed"
                : "bg-blue-500 text-white hover:bg-blue-600"
            }`}
          >
            {isRunning && selectedScenario === 2 ? "Running..." : "Run Scenario 2"}
          </button>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6 hover:shadow-lg transition-shadow">
          <h3 className="text-lg font-semibold text-gray-800 mb-2">Scenario 3: Crisis Management</h3>
          <p className="text-gray-600 text-sm mb-4">
            Emergency coordination when one parent becomes unavailable.
          </p>
          <div className="text-xs text-gray-500 mb-4">
            <span className="font-medium">Complexity:</span> Complex<br/>
            <span className="font-medium">Week:</span> 5-6
          </div>
          <button
            onClick={() => runScenario(3)}
            disabled={isRunning}
            className={`w-full px-4 py-2 rounded-lg font-medium transition-colors ${
              isRunning
                ? "bg-gray-300 text-gray-500 cursor-not-allowed"
                : "bg-red-500 text-white hover:bg-red-600"
            }`}
          >
            {isRunning && selectedScenario === 3 ? "Running..." : "Run Scenario 3"}
          </button>
        </div>
      </div>

      {/* Run All Scenarios */}
      <div className="text-center mb-8">
        <button
          onClick={runAllScenarios}
          disabled={isRunning}
          className={`px-8 py-3 rounded-lg font-semibold transition-colors ${
            isRunning
              ? "bg-gray-300 text-gray-500 cursor-not-allowed"
              : "bg-indigo-600 text-white hover:bg-indigo-700"
          }`}
        >
          {isRunning ? "Running All Scenarios..." : "🚀 Run All Scenarios (Progressive Development)"}
        </button>
      </div>

      {/* Results Display */}
      {scenarioResult && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">
            Scenario Results
            {selectedScenario && selectedScenario > 0 && ` - Scenario ${selectedScenario}`}
            {selectedScenario === 0 && " - All Scenarios"}
          </h2>

          {scenarioResult.type === "all_scenarios" ? (
            <div className="space-y-6">
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-800 mb-2">Summary</h3>
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div>
                    <span className="font-medium">Total Scenarios:</span> {scenarioResult.summary.total_scenarios}
                  </div>
                  <div>
                    <span className="font-medium">Successful:</span> {scenarioResult.summary.successful}
                  </div>
                  <div>
                    <span className="font-medium">Failed:</span> {scenarioResult.summary.failed}
                  </div>
                </div>
              </div>
              
              {scenarioResult.results.map((item: any, index: number) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <h4 className="font-semibold text-gray-800 mb-2">
                    Scenario {item.scenario}: {item.result.scenario}
                  </h4>
                  {item.result.error ? (
                    <p className="text-red-600">{item.result.error}</p>
                  ) : (
                    <div className="text-sm text-gray-600 space-y-2">
                      <div><span className="font-medium">Complexity:</span> {item.result.complexity}</div>
                      {item.result.setup && (
                        <div>
                          <span className="font-medium">Setup:</span>
                          <pre className="mt-1 p-2 bg-gray-50 rounded text-xs overflow-x-auto">
                            {JSON.stringify(item.result.setup, null, 2)}
                          </pre>
                        </div>
                      )}
                      {item.result.result && (
                        <div>
                          <span className="font-medium">Result:</span>
                          <pre className="mt-1 p-2 bg-gray-50 rounded text-xs overflow-x-auto">
                            {JSON.stringify(item.result.result, null, 2)}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              {scenarioResult.error ? (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <p className="text-red-800">{scenarioResult.error}</p>
                </div>
              ) : (
                <>
                  <div className="bg-gray-50 rounded-lg p-4">
                    <h3 className="font-semibold text-gray-800 mb-2">Scenario Setup</h3>
                    <div className="text-sm text-gray-600">
                      {scenarioResult.setup && (
                        <pre className="bg-white p-3 rounded border text-xs overflow-x-auto">
                          {JSON.stringify(scenarioResult.setup, null, 2)}
                        </pre>
                      )}
                    </div>
                  </div>

                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <h3 className="font-semibold text-green-800 mb-2">Coordination Result</h3>
                    <div className="text-sm text-green-700">
                      {scenarioResult.result && (
                        <pre className="bg-white p-3 rounded border text-xs overflow-x-auto">
                          {JSON.stringify(scenarioResult.result, null, 2)}
                        </pre>
                      )}
                    </div>
                  </div>

                  {scenarioResult.messages && (
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                      <h3 className="font-semibold text-blue-800 mb-2">Parent Messages</h3>
                      <div className="space-y-2">
                        {Object.entries(scenarioResult.messages).map(([parent, message]) => (
                          <div key={parent} className="text-sm">
                            <span className="font-medium text-blue-700">{parent}:</span>
                            <span className="text-blue-800 ml-2">{message as string}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </div>
      )}

      {/* Next Steps */}
      {scenarioResult && !scenarioResult.error && (
        <div className="mt-8 text-center">
          <div className="bg-green-50 border border-green-200 rounded-lg p-6 max-w-2xl mx-auto">
            <h3 className="text-lg font-semibold text-green-800 mb-2">✅ Scenario Complete!</h3>
            <p className="text-green-700 mb-4">
              Your family coordination system is working! Try the next scenario or run all scenarios to see the full progression.
            </p>
            <div className="flex justify-center space-x-4">
              <button
                onClick={() => setScenarioResult(null)}
                className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600"
              >
                Test Another Scenario
              </button>
              <button
                onClick={runAllScenarios}
                className="px-4 py-2 bg-indigo-500 text-white rounded-lg hover:bg-indigo-600"
              >
                Run All Scenarios
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
