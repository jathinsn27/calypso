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

interface CoordinatorViewProps {
  familyConfig: FamilyConfig;
}

export function CoordinatorView({ familyConfig }: CoordinatorViewProps) {
  const [activeTab, setActiveTab] = useState<"overview" | "requests" | "optimization" | "analytics">("overview");

  // Mock coordination requests
  const coordinationRequests = [
    {
      id: 1,
      child: familyConfig.children[0]?.name || "Child",
      activity: "Soccer Practice",
      time: "3:30 PM",
      location: "Community Park",
      reason: "Weather cancellation",
      urgency: "medium",
      status: "pending",
      requestedBy: familyConfig.parents[0]?.name || "Parent",
      assignedTo: null,
      coordinationTime: null
    },
    {
      id: 2,
      child: familyConfig.children[1]?.name || "Child",
      activity: "Piano Lesson",
      time: "4:00 PM",
      location: "Music School",
      reason: "Teacher unavailable",
      urgency: "high",
      status: "resolved",
      requestedBy: familyConfig.parents[1]?.name || "Parent",
      assignedTo: familyConfig.parents[0]?.name || "Parent",
      coordinationTime: 2.5
    }
  ];

  // Mock optimization suggestions
  const optimizationSuggestions = [
    {
      id: 1,
      type: "route_optimization",
      description: "Combine pickup routes for Emma and Jake on Tuesday",
      potentialSavings: "15 minutes travel time",
      difficulty: "easy",
      status: "pending"
    },
    {
      id: 2,
      type: "schedule_adjustment",
      description: "Move Emma's piano lesson to 4:30 PM to avoid overlap",
      potentialSavings: "30 minutes coordination time",
      difficulty: "medium",
      status: "implemented"
    }
  ];

  // Mock coordination analytics
  const coordinationAnalytics = {
    totalRequests: coordinationRequests.length,
    resolvedRequests: coordinationRequests.filter(r => r.status === "resolved").length,
    avgCoordinationTime: coordinationRequests
      .filter(r => r.coordinationTime)
      .reduce((sum, r) => sum + (r.coordinationTime || 0), 0) / 
      coordinationRequests.filter(r => r.coordinationTime).length || 0,
    parentEfficiency: {
      [familyConfig.parents[0]?.name || "Parent 1"]: 85,
      [familyConfig.parents[1]?.name || "Parent 2"]: 92
    }
  };

  const renderOverview = () => (
    <div className="space-y-6">
      {/* Coordination Status */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold text-gray-900">Coordination Status</h3>
          <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-medium">
            System Active
          </span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{coordinationAnalytics.totalRequests}</div>
            <div className="text-sm text-gray-600">Total Requests</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">{coordinationAnalytics.resolvedRequests}</div>
            <div className="text-sm text-gray-600">Resolved</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">
              {coordinationAnalytics.avgCoordinationTime.toFixed(1)}m
            </div>
            <div className="text-sm text-gray-600">Avg Time</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-orange-600">
              {Math.round((coordinationAnalytics.resolvedRequests / coordinationAnalytics.totalRequests) * 100)}%
            </div>
            <div className="text-sm text-gray-600">Success Rate</div>
          </div>
        </div>
      </div>

      {/* Active Requests */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Active Coordination Requests</h3>
        </div>
        <div className="p-6">
          {coordinationRequests.filter(r => r.status === "pending").length > 0 ? (
            <div className="space-y-4">
              {coordinationRequests
                .filter(r => r.status === "pending")
                .map((request) => (
                  <div key={request.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-3">
                        <span className={`w-3 h-3 rounded-full ${
                          request.urgency === "high" ? "bg-red-500" : "bg-yellow-500"
                        }`}></span>
                        <h4 className="font-medium text-gray-900">
                          {request.child} - {request.activity}
                        </h4>
                      </div>
                      <span className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded text-xs">
                        {request.urgency} priority
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                      <div>
                        <p className="text-sm text-gray-600">Time: {request.time}</p>
                        <p className="text-sm text-gray-600">Location: {request.location}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Reason: {request.reason}</p>
                        <p className="text-sm text-gray-600">Requested by: {request.requestedBy}</p>
                      </div>
                    </div>
                    
                    <div className="flex space-x-3">
                      <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm">
                        🎯 Optimize Assignment
                      </button>
                      <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm">
                        ✅ Auto-Resolve
                      </button>
                      <button className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors text-sm">
                        📊 View Details
                      </button>
                    </div>
                  </div>
                ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <span className="text-4xl">✅</span>
              <p className="mt-2 text-gray-500">No pending coordination requests</p>
            </div>
          )}
        </div>
      </div>

      {/* System Health */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">System Health</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Coordination Engine</span>
              <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Healthy</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Parent Communication</span>
              <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Active</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Optimization Algorithm</span>
              <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Running</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Emergency Response</span>
              <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Ready</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  const renderRequests = () => (
    <div className="space-y-6">
      {/* All Requests */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">All Coordination Requests</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {coordinationRequests.map((request) => (
              <div key={request.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <span className={`w-3 h-3 rounded-full ${
                      request.urgency === "high" ? "bg-red-500" : "bg-yellow-500"
                    }`}></span>
                    <h4 className="font-medium text-gray-900">
                      {request.child} - {request.activity}
                    </h4>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 rounded text-xs ${
                      request.status === "resolved" 
                        ? "bg-green-100 text-green-800" 
                        : "bg-yellow-100 text-yellow-800"
                    }`}>
                      {request.status}
                    </span>
                    <span className={`px-2 py-1 rounded text-xs ${
                      request.urgency === "high" ? "bg-red-100 text-red-800" : "bg-yellow-100 text-yellow-800"
                    }`}>
                      {request.urgency}
                    </span>
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <div>
                    <p className="text-sm text-gray-600">Time: {request.time}</p>
                    <p className="text-sm text-gray-600">Location: {request.location}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Reason: {request.reason}</p>
                    <p className="text-sm text-gray-600">Requested by: {request.requestedBy}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">
                      Assigned to: {request.assignedTo || "Unassigned"}
                    </p>
                    {request.coordinationTime && (
                      <p className="text-sm text-gray-600">
                        Time to resolve: {request.coordinationTime} minutes
                      </p>
                    )}
                  </div>
                </div>
                
                {request.status === "pending" && (
                  <div className="flex space-x-3">
                    <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm">
                      🎯 Optimize Assignment
                    </button>
                    <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm">
                      ✅ Auto-Resolve
                    </button>
                    <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm">
                      📱 Notify Parents
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Request Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-blue-600 mb-2">
            {coordinationRequests.filter(r => r.urgency === "high").length}
          </div>
          <div className="text-sm text-gray-600">High Priority</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-green-600 mb-2">
            {coordinationRequests.filter(r => r.status === "resolved").length}
          </div>
          <div className="text-sm text-gray-600">Resolved</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-orange-600 mb-2">
            {coordinationRequests.filter(r => r.status === "pending").length}
          </div>
          <div className="text-sm text-gray-600">Pending</div>
        </div>
      </div>
    </div>
  );

  const renderOptimization = () => (
    <div className="space-y-6">
      {/* Optimization Suggestions */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Optimization Suggestions</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {optimizationSuggestions.map((suggestion) => (
              <div key={suggestion.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <span className={`w-3 h-3 rounded-full ${
                      suggestion.difficulty === "easy" ? "bg-green-500" : "bg-yellow-500"
                    }`}></span>
                    <h4 className="font-medium text-gray-900">{suggestion.type.replace("_", " ").toUpperCase()}</h4>
                  </div>
                  <span className={`px-2 py-1 rounded text-xs ${
                    suggestion.status === "implemented" 
                      ? "bg-green-100 text-green-800" 
                      : "bg-yellow-100 text-yellow-800"
                  }`}>
                    {suggestion.status}
                  </span>
                </div>
                
                <p className="text-gray-700 mb-3">{suggestion.description}</p>
                
                <div className="flex items-center justify-between">
                  <span className="text-sm text-green-600 font-medium">
                    Potential savings: {suggestion.potentialSavings}
                  </span>
                  <span className="text-sm text-gray-500">
                    Difficulty: {suggestion.difficulty}
                  </span>
                </div>
                
                {suggestion.status === "pending" && (
                  <div className="mt-3 flex space-x-3">
                    <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm">
                      ✅ Implement
                    </button>
                    <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm">
                      📊 Analyze Impact
                    </button>
                    <button className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors text-sm">
                      ❌ Dismiss
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Manual Optimization */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Manual Optimization</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Child
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900">
                <option value="">Choose a child</option>
                {familyConfig.children.map((child, index) => (
                  <option key={index} value={child.name}>
                    {child.name} (Age {child.age})
                  </option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Activity
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900">
                <option value="">Choose an activity</option>
                {familyConfig.children.flatMap(child => 
                  child.activities.map(activity => ({
                    child: child.name,
                    ...activity
                  }))
                ).map((activity, index) => (
                  <option key={index} value={index}>
                    {activity.child} - {activity.name} ({activity.day} {activity.time})
                  </option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Optimization Type
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900">
                <option value="pickup_assignment">Pickup Assignment</option>
                <option value="route_optimization">Route Optimization</option>
                <option value="schedule_adjustment">Schedule Adjustment</option>
                <option value="emergency_coordination">Emergency Coordination</option>
              </select>
            </div>
            
            <div className="flex space-x-3">
              <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors">
                🎯 Run Optimization
              </button>
              <button className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors">
                📊 Preview Results
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  const renderAnalytics = () => (
    <div className="space-y-6">
      {/* Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Coordination Performance</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Success Rate</span>
              <span className="text-lg font-semibold text-green-600">
                {Math.round((coordinationAnalytics.resolvedRequests / coordinationAnalytics.totalRequests) * 100)}%
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Avg Response Time</span>
              <span className="text-lg font-semibold text-blue-600">
                {coordinationAnalytics.avgCoordinationTime.toFixed(1)} min
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">System Uptime</span>
              <span className="text-lg font-semibold text-purple-600">99.9%</span>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Parent Efficiency</h3>
          <div className="space-y-4">
            {Object.entries(coordinationAnalytics.parentEfficiency).map(([parent, efficiency]) => (
              <div key={parent} className="flex items-center justify-between">
                <span className="text-sm text-gray-600">{parent}</span>
                <div className="flex items-center space-x-2">
                  <div className="w-20 bg-gray-200 rounded-full h-2">
                    <div 
                      className="bg-green-500 h-2 rounded-full" 
                      style={{ width: `${efficiency}%` }}
                    ></div>
                  </div>
                  <span className="text-sm font-medium text-gray-900">{efficiency}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Trend Analysis */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Weekly Trends</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-7 gap-2">
            {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day, index) => {
              const dayRequests = coordinationRequests.filter(r => 
                r.time.includes("PM") && index < 5 // Mock: weekdays have more requests
              );
              
              return (
                <div key={day} className="text-center">
                  <div className="text-sm font-medium text-gray-700 mb-2">{day}</div>
                  <div className="w-8 h-8 mx-auto rounded-full bg-gray-100 flex items-center justify-center">
                    <span className="text-xs text-gray-600">{dayRequests.length}</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* System Recommendations */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">System Recommendations</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h4 className="font-medium text-blue-800 mb-2">Performance Improvement</h4>
              <p className="text-blue-700 text-sm">
                Consider implementing route optimization for Tuesday activities to reduce travel time by 15-20%.
              </p>
            </div>
            
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <h4 className="font-medium text-green-800 mb-2">Efficiency Boost</h4>
              <p className="text-green-700 text-sm">
                Parent availability patterns suggest optimal pickup windows between 3:30-4:30 PM.
              </p>
            </div>
            
            <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
              <h4 className="font-medium text-yellow-800 mb-2">Risk Mitigation</h4>
              <p className="text-yellow-700 text-sm">
                High cancellation probability detected for outdoor activities. Consider backup plans.
              </p>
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
            <h1 className="text-2xl font-bold text-gray-900">Coordination Engine</h1>
            <p className="text-gray-600">Intelligent family coordination management</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">Last Updated</p>
            <p className="text-sm font-medium text-gray-900">
              {new Date().toLocaleTimeString()}
            </p>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6">
            {[
              { key: "overview", label: "Overview", icon: "📊" },
              { key: "requests", label: "Requests", icon: "📋" },
              { key: "optimization", label: "Optimization", icon: "🎯" },
              { key: "analytics", label: "Analytics", icon: "📈" }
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
      {activeTab === "requests" && renderRequests()}
      {activeTab === "optimization" && renderOptimization()}
      {activeTab === "analytics" && renderAnalytics()}
    </div>
  );
}