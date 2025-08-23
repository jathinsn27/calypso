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

interface FamilyDashboardProps {
  familyConfig: FamilyConfig;
}

export function FamilyDashboard({ familyConfig }: FamilyDashboardProps) {
  const [selectedView, setSelectedView] = useState<"overview" | "schedule" | "coordination">("overview");

  // Calculate summary statistics
  const totalActivities = familyConfig.children.reduce((sum, child) => sum + child.activities.length, 0);
  const totalScenarios = Object.keys(familyConfig.progressive_scenarios).length;
  const avgParentAvailability = familyConfig.parents.reduce((sum, parent) => sum + parent.availability_score, 0) / familyConfig.parents.length;

  // Get today's activities (simplified - in real app would use actual date)
  const todayActivities = familyConfig.children.flatMap(child =>
    child.activities
      .filter(activity => activity.day.toLowerCase() === "tuesday") // Mock today as Tuesday
      .map(activity => ({
        child: child.name,
        ...activity
      }))
  );

  // Mock recent coordination events
  const recentEvents = [
    {
      id: 1,
      type: "pickup_request",
      description: `${familyConfig.children[0]?.name || "Child"}'s soccer practice cancelled`,
      time: "2 hours ago",
      status: "resolved"
    },
    {
      id: 2,
      type: "schedule_change",
      description: "Piano lesson moved to 4:00 PM",
      time: "1 day ago",
      status: "pending"
    }
  ];

  const renderOverview = () => (
    <div className="space-y-6">
      {/* Family Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <span className="text-2xl">👨‍👩‍👧‍👦</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Family Members</p>
              <p className="text-2xl font-bold text-gray-900">{familyConfig.parents.length + familyConfig.children.length}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <span className="text-2xl">📅</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Activities</p>
              <p className="text-2xl font-bold text-gray-900">{totalActivities}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <span className="text-2xl">🧪</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Scenarios</p>
              <p className="text-2xl font-bold text-gray-900">{totalScenarios}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-2 bg-orange-100 rounded-lg">
              <span className="text-2xl">⭐</span>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Avg Availability</p>
              <p className="text-2xl font-bold text-gray-900">{avgParentAvailability.toFixed(1)}/10</p>
            </div>
          </div>
        </div>
      </div>

      {/* Family Members */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Family Members</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {/* Parents */}
            <div>
              <h4 className="text-md font-medium text-gray-700 mb-3">Parents</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {familyConfig.parents.map((parent, index) => (
                  <div key={index} className="bg-gray-50 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h5 className="font-medium text-gray-900">{parent.name}</h5>
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        parent.availability_score >= 7 ? "bg-green-100 text-green-800" :
                        parent.availability_score >= 4 ? "bg-yellow-100 text-yellow-800" :
                        "bg-red-100 text-red-800"
                      }`}>
                        Score: {parent.availability_score}/10
                      </span>
                    </div>
                    <p className="text-sm text-gray-600">{parent.work_schedule}</p>
                    <p className="text-sm text-gray-600">{parent.pickup_preference}</p>
                    <p className="text-sm text-gray-600">{parent.work_location}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Children */}
            <div>
              <h4 className="text-md font-medium text-gray-700 mb-3">Children</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {familyConfig.children.map((child, index) => (
                  <div key={index} className="bg-gray-50 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h5 className="font-medium text-gray-900">{child.name}</h5>
                      <span className="text-sm text-gray-500">Age {child.age}</span>
                    </div>
                    <p className="text-sm text-gray-600">
                      Activities: {child.activities.length}
                    </p>
                    {child.preferred_pickup_parent && (
                      <p className="text-sm text-gray-600">
                        Preferred: {child.preferred_pickup_parent}
                      </p>
                    )}
                    {child.special_needs && (
                      <p className="text-sm text-gray-600">
                        Special needs: {child.special_needs}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  const renderSchedule = () => (
    <div className="space-y-6">
      {/* Today's Activities */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Today&apos;s Activities</h3>
          <p className="text-sm text-gray-600">Tuesday Schedule</p>
        </div>
        <div className="p-6">
          {todayActivities.length > 0 ? (
            <div className="space-y-4">
              {todayActivities.map((activity, index) => (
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
                      Scheduled
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <span className="text-4xl">📅</span>
              <p className="mt-2 text-gray-500">No activities scheduled for today</p>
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
            {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day, index) => {
              const dayActivities = familyConfig.children.flatMap(child =>
                child.activities.filter(activity => 
                  activity.day.toLowerCase() === day.toLowerCase()
                )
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
      {/* Recent Events */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Recent Coordination Events</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {recentEvents.map((event) => (
              <div key={event.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className={`w-3 h-3 rounded-full ${
                    event.type === "pickup_request" ? "bg-blue-500" : "bg-yellow-500"
                  }`}></div>
                  <div>
                    <h4 className="font-medium text-gray-900">{event.description}</h4>
                    <p className="text-sm text-gray-600">{event.time}</p>
                  </div>
                </div>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                  event.status === "resolved" 
                    ? "bg-green-100 text-green-800" 
                    : "bg-yellow-100 text-yellow-800"
                }`}>
                  {event.status}
                </span>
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
              <p className="text-sm text-gray-500">Coordinate with other parent</p>
            </button>
            
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">🔄</span>
              <p className="mt-2 font-medium">Update Schedule</p>
              <p className="text-sm text-gray-500">Modify activity times</p>
            </button>
            
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">🚨</span>
              <p className="mt-2 font-medium">Emergency Alert</p>
              <p className="text-sm text-gray-500">Urgent coordination needed</p>
            </button>
            
            <button className="p-4 border-2 border-dashed border-gray-300 rounded-lg text-center hover:border-indigo-400 hover:text-indigo-600 transition-colors">
              <span className="text-2xl">📊</span>
              <p className="mt-2 font-medium">View Reports</p>
              <p className="text-sm text-gray-500">Coordination analytics</p>
            </button>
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
            <h1 className="text-2xl font-bold text-gray-900">{familyConfig.family_name}</h1>
            <p className="text-gray-600">Family Coordination Dashboard</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">Setup Date</p>
            <p className="text-sm font-medium text-gray-900">
              {new Date(familyConfig.setup_date).toLocaleDateString()}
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
              { key: "schedule", label: "Schedule", icon: "📅" },
              { key: "coordination", label: "Coordination", icon: "🎯" }
            ].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setSelectedView(tab.key as any)}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  selectedView === tab.key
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
      {selectedView === "overview" && renderOverview()}
      {selectedView === "schedule" && renderSchedule()}
      {selectedView === "coordination" && renderCoordination()}
    </div>
  );
}