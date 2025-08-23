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

interface ParentInterfaceProps {
  familyConfig: FamilyConfig;
}

export function ParentInterface({ familyConfig }: ParentInterfaceProps) {
  const [selectedParent, setSelectedParent] = useState<string>(familyConfig.parents[0]?.name || "");
  const [activeTab, setActiveTab] = useState<"overview" | "schedule" | "coordination" | "preferences">("overview");

  // Get selected parent data
  const currentParent = familyConfig.parents.find(p => p.name === selectedParent) || familyConfig.parents[0];

  // Get activities for selected parent's children
  const parentActivities = familyConfig.children
    .filter(child => child.preferred_pickup_parent === selectedParent)
    .flatMap(child => child.activities.map(activity => ({
      child: child.name,
      ...activity
    })));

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
      status: "pending"
    },
    {
      id: 2,
      child: familyConfig.children[1]?.name || "Child",
      activity: "Piano Lesson",
      time: "4:00 PM",
      location: "Music School",
      reason: "Teacher unavailable",
      urgency: "high",
      status: "resolved"
    }
  ];

  const renderOverview = () => (
    <div className="space-y-6">
      {/* Parent Status Card */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold text-gray-900">Parent Status</h3>
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            currentParent.availability_score >= 7 ? "bg-green-100 text-green-800" :
            currentParent.availability_score >= 4 ? "bg-yellow-100 text-yellow-800" :
            "bg-red-100 text-red-800"
          }`}>
            Availability Score: {currentParent.availability_score}/10
          </span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{currentParent.work_schedule}</div>
            <div className="text-sm text-gray-600">Work Schedule</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">{currentParent.pickup_preference}</div>
            <div className="text-sm text-gray-600">Pickup Preference</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">{currentParent.work_location}</div>
            <div className="text-sm text-gray-600">Work Location</div>
          </div>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-blue-600 mb-2">
            {parentActivities.length}
          </div>
          <div className="text-sm text-gray-600">Assigned Activities</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-green-600 mb-2">
            {coordinationRequests.filter(r => r.status === "resolved").length}
          </div>
          <div className="text-sm text-gray-600">Completed Requests</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-orange-600 mb-2">
            {coordinationRequests.filter(r => r.status === "pending").length}
          </div>
          <div className="text-sm text-gray-600">Pending Requests</div>
        </div>
      </div>
    </div>
  );

  const renderSchedule = () => (
    <div className="space-y-6">
      {/* Today's Schedule */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Today&apos;s Schedule</h3>
          <p className="text-sm text-gray-600">Tuesday Activities</p>
        </div>
        <div className="p-6">
          {parentActivities.length > 0 ? (
            <div className="space-y-4">
              {parentActivities
                .filter(activity => activity.day.toLowerCase() === "tuesday")
                .map((activity, index) => (
                  <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center space-x-4">
                      <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                      <div>
                        <h4 className="font-medium text-gray-900">{activity.name}</h4>
                        <p className="text-sm text-gray-600">{activity.child} • {activity.time}</p>
                        <p className="text-sm text-gray-600">{activity.location}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        Assigned
                      </span>
                    </div>
                  </div>
                ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <span className="text-4xl">📅</span>
              <p className="mt-2 text-gray-500">No activities assigned for today</p>
            </div>
          )}
        </div>
      </div>

      {/* Weekly Overview */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Weekly Overview</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-7 gap-2">
            {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day) => {
              const dayActivities = parentActivities.filter(activity => 
                activity.day.toLowerCase() === day.toLowerCase()
              );
              
              return (
                <div key={day} className="text-center">
                  <div className="text-sm font-medium text-gray-700 mb-2">{day}</div>
                  <div className="w-8 h-8 mx-auto rounded-full bg-gray-100 flex items-center justify-center">
                    <span className="text-xs text-gray-600">{dayActivities.length}</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );

  const renderCoordination = () => (
    <div className="space-y-6">
      {/* Active Requests */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Coordination Requests</h3>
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
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    request.status === "resolved" 
                      ? "bg-green-100 text-green-800" 
                      : "bg-yellow-100 text-yellow-800"
                  }`}>
                    {request.status}
                  </span>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  <div>
                    <p className="text-sm text-gray-600">Time: {request.time}</p>
                    <p className="text-sm text-gray-600">Location: {request.location}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Reason: {request.reason}</p>
                    <p className="text-sm text-gray-600">Urgency: {request.urgency}</p>
                  </div>
                </div>
                
                {request.status === "pending" && (
                  <div className="flex space-x-3">
                    <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm">
                      Accept Request
                    </button>
                    <button className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors text-sm">
                      Decline
                    </button>
                    <button className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors text-sm">
                      Request More Info
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Quick Actions</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">📞</span>
              <p className="mt-2 font-medium">Request Pickup</p>
              <p className="text-sm text-gray-500">Ask other parent for help</p>
            </button>
            
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">🔄</span>
              <p className="mt-2 font-medium">Update Availability</p>
              <p className="text-sm text-gray-500">Change pickup preferences</p>
            </button>
            
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">📱</span>
              <p className="mt-2 font-medium">Send Message</p>
              <p className="text-sm text-gray-500">Communicate with other parent</p>
            </button>
            
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">📊</span>
              <p className="mt-2 font-medium">View History</p>
              <p className="text-sm text-gray-500">Past coordination events</p>
            </button>
          </div>
        </div>
      </div>
    </div>
  );

  const renderPreferences = () => (
    <div className="space-y-6">
      {/* Current Preferences */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Current Preferences</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Work Schedule</span>
              <span className="text-gray-900">{currentParent.work_schedule}</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Pickup Preference</span>
              <span className="text-gray-900">{currentParent.pickup_preference}</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Work Location</span>
              <span className="text-gray-900">{currentParent.work_location}</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Availability Score</span>
              <span className="text-gray-900">{currentParent.availability_score}/10</span>
            </div>
          </div>
        </div>
      </div>

      {/* Family Preferences */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Family Coordination Preferences</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Coordination Time Limit</span>
              <span className="text-gray-900">{familyConfig.preferences.coordination_time_limit} minutes</span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Prefer Child Preferences</span>
              <span className="text-gray-900">
                {familyConfig.preferences.prefer_child_preferences ? "Yes" : "No"}
              </span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Optimize Travel Time</span>
              <span className="text-gray-900">
                {familyConfig.preferences.optimize_travel_time ? "Yes" : "No"}
              </span>
            </div>
            
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <span className="font-medium text-gray-700">Emergency Response Time</span>
              <span className="text-gray-900">{familyConfig.preferences.emergency_response_time} minutes</span>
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
            <h1 className="text-2xl font-bold text-gray-900">Parent Interface</h1>
            <p className="text-gray-600">Manage your family coordination preferences</p>
          </div>
          
          {/* Parent Selector */}
          <div className="flex items-center space-x-4">
            <label className="text-sm font-medium text-gray-700">Select Parent:</label>
            <select
              value={selectedParent}
              onChange={(e) => setSelectedParent(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
            >
              {familyConfig.parents.map((parent, index) => (
                <option key={index} value={parent.name}>
                  {parent.name}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6">
            {[
              { key: "overview", label: "Overview", icon: "📊" },
              { key: "schedule", label: "Schedule", icon: "📅" },
              { key: "coordination", label: "Coordination", icon: "🎯" },
              { key: "preferences", label: "Preferences", icon: "⚙️" }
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
      {activeTab === "schedule" && renderSchedule()}
      {activeTab === "coordination" && renderCoordination()}
      {activeTab === "preferences" && renderPreferences()}
    </div>
  );
}