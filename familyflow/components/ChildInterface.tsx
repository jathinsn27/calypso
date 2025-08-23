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

interface ChildInterfaceProps {
  familyConfig: FamilyConfig;
}

export function ChildInterface({ familyConfig }: ChildInterfaceProps) {
  const [selectedChild, setSelectedChild] = useState<string>(familyConfig.children[0]?.name || "");
  const [activeTab, setActiveTab] = useState<"overview" | "schedule" | "communication" | "emergency">("overview");

  // Get selected child data
  const currentChild = familyConfig.children.find(c => c.name === selectedChild) || familyConfig.children[0];

  // Get today's activities for selected child
  const todayActivities = currentChild.activities.filter(
    activity => activity.day.toLowerCase() === "tuesday" // Mock today as Tuesday
  );

  // Mock messages from parents
  const messages = [
    {
      id: 1,
      from: "Mom",
      message: "Hi sweetie! I'll be picking you up from soccer today at 4:00 PM.",
      time: "2 hours ago",
      type: "pickup_update"
    },
    {
      id: 2,
      from: "Dad",
      message: "How was your piano lesson? Did you practice the new song?",
      time: "1 day ago",
      type: "check_in"
    }
  ];

  // Mock emergency contacts
  const emergencyContacts = [
    { name: "Mom", phone: "555-0101", available: true },
    { name: "Dad", phone: "555-0102", available: true },
    { name: "Coach/Instructor", phone: "555-0200", available: false },
    { name: "Emergency Services", phone: "911", available: true }
  ];

  const renderOverview = () => (
    <div className="space-y-6">
      {/* Child Status Card */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold text-gray-900">Child Status</h3>
          <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
            Age {currentChild.age}
          </span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{currentChild.activities.length}</div>
            <div className="text-sm text-gray-600">Total Activities</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {currentChild.preferred_pickup_parent || "None"}
            </div>
            <div className="text-sm text-gray-600">Preferred Pickup</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">
              {currentChild.special_needs ? "Yes" : "No"}
            </div>
            <div className="text-sm text-gray-600">Special Needs</div>
          </div>
        </div>
      </div>

      {/* Today's Summary */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Today&apos;s Summary</h3>
          <p className="text-sm text-gray-600">Tuesday Overview</p>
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
                      <p className="text-sm text-gray-600">{activity.time} • {activity.location}</p>
                      <p className="text-sm text-gray-600">Duration: {activity.duration}</p>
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

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-blue-600 mb-2">
            {currentChild.activities.length}
          </div>
          <div className="text-sm text-gray-600">Weekly Activities</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-green-600 mb-2">
            {currentChild.activities.filter(a => a.day.toLowerCase() === "tuesday").length}
          </div>
          <div className="text-sm text-gray-600">Today&apos;s Activities</div>
        </div>
        
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <div className="text-3xl font-bold text-purple-600 mb-2">
            {currentChild.preferred_pickup_parent ? "1" : "0"}
          </div>
          <div className="text-sm text-gray-600">Preferred Parent</div>
        </div>
      </div>
    </div>
  );

  const renderSchedule = () => (
    <div className="space-y-6">
      {/* Weekly Schedule */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Weekly Schedule</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].map((day) => {
              const dayActivities = currentChild.activities.filter(
                activity => activity.day.toLowerCase() === day.toLowerCase()
              );
              
              return (
                <div key={day} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <h4 className="font-medium text-gray-900">{day}</h4>
                    <span className="text-sm text-gray-500">
                      {dayActivities.length} activity{dayActivities.length !== 1 ? 's' : ''}
                    </span>
                  </div>
                  
                  {dayActivities.length > 0 ? (
                    <div className="space-y-2">
                      {dayActivities.map((activity, index) => (
                        <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                          <div>
                            <h5 className="font-medium text-gray-900">{activity.name}</h5>
                            <p className="text-sm text-gray-600">{activity.time} • {activity.location}</p>
                          </div>
                          <div className="text-right">
                            <span className="text-xs text-gray-500">{activity.duration}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-4 text-gray-500">
                      No activities scheduled
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Activity Details */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Activity Details</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {currentChild.activities.map((activity, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-medium text-gray-900">{activity.name}</h4>
                  <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">
                    {activity.day}
                  </span>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-gray-600">Time: {activity.time}</p>
                    <p className="text-sm text-gray-600">Location: {activity.location}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Duration: {activity.duration}</p>
                    <p className="text-sm text-gray-600">Contact: {activity.emergency_contact}</p>
                  </div>
                </div>
                
                <div className="mt-3 pt-3 border-t border-gray-200">
                  <p className="text-xs text-gray-500">
                    Cancellation probability: {(activity.cancellation_probability * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const renderCommunication = () => (
    <div className="space-y-6">
      {/* Messages from Parents */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Messages from Parents</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {messages.map((message) => (
              <div key={message.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <span className={`w-3 h-3 rounded-full ${
                      message.type === "pickup_update" ? "bg-blue-500" : "bg-green-500"
                    }`}></span>
                    <h4 className="font-medium text-gray-900">{message.from}</h4>
                  </div>
                  <span className="text-sm text-gray-500">{message.time}</span>
                </div>
                
                <p className="text-gray-700 mb-3">{message.message}</p>
                
                <div className="flex space-x-2">
                  <button className="px-3 py-1 bg-blue-100 text-blue-700 rounded text-sm hover:bg-blue-200 transition-colors">
                    👍 Got it!
                  </button>
                  <button className="px-3 py-1 bg-gray-100 text-gray-700 rounded text-sm hover:bg-gray-200 transition-colors">
                    ❓ Ask question
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Send Message */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Send Message</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                To Parent
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900">
                <option value="">Select a parent</option>
                {familyConfig.parents.map((parent, index) => (
                  <option key={index} value={parent.name}>
                    {parent.name}
                  </option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Message
              </label>
              <textarea
                rows={4}
                placeholder="Type your message here..."
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
              ></textarea>
            </div>
            
            <div className="flex space-x-3">
              <button className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors">
                📤 Send Message
              </button>
              <button className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors">
                📷 Add Photo
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  const renderEmergency = () => (
    <div className="space-y-6">
      {/* Emergency Contacts */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Emergency Contacts</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {emergencyContacts.map((contact, index) => (
              <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className={`w-3 h-3 rounded-full ${
                    contact.available ? "bg-green-500" : "bg-red-500"
                  }`}></div>
                  <div>
                    <h4 className="font-medium text-gray-900">{contact.name}</h4>
                    <p className="text-sm text-gray-600">{contact.phone}</p>
                  </div>
                </div>
                <div className="text-right">
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    contact.available 
                      ? "bg-green-100 text-green-800" 
                      : "bg-red-100 text-red-800"
                  }`}>
                    {contact.available ? "Available" : "Unavailable"}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Emergency Actions */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Emergency Actions</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <button className="p-6 border-2 border-red-300 rounded-lg text-center hover:border-red-400 hover:text-red-600 transition-colors bg-red-50">
              <span className="text-4xl">🚨</span>
              <p className="mt-3 font-medium text-red-700">Emergency Alert</p>
              <p className="text-sm text-red-600">Immediate help needed</p>
            </button>
            
            <button className="p-6 border-2 border-yellow-300 rounded-lg text-center hover:border-yellow-400 hover:text-yellow-600 transition-colors bg-yellow-50">
              <span className="text-4xl">⚠️</span>
              <p className="mt-3 font-medium text-yellow-700">Urgent Request</p>
              <p className="text-sm text-yellow-600">Quick assistance needed</p>
            </button>
            
            <button className="p-6 border-2 border-blue-300 rounded-lg text-center hover:border-blue-400 hover:text-blue-600 transition-colors bg-blue-50">
              <span className="text-4xl">📞</span>
              <p className="mt-3 font-medium text-blue-700">Call Parent</p>
              <p className="text-sm text-blue-600">Direct communication</p>
            </button>
            
            <button className="p-6 border-2 border-green-300 rounded-lg text-center hover:border-green-400 hover:text-green-600 transition-colors bg-green-50">
              <span className="text-4xl">📍</span>
              <p className="mt-3 font-medium text-green-700">Share Location</p>
              <p className="text-sm text-green-600">Let parents know where you are</p>
            </button>
          </div>
        </div>
      </div>

      {/* Safety Information */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Safety Information</h3>
        </div>
        <div className="p-6">
          <div className="space-y-4">
            {currentChild.special_needs && (
              <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                <h4 className="font-medium text-yellow-800 mb-2">Special Needs</h4>
                <p className="text-yellow-700">{currentChild.special_needs}</p>
              </div>
            )}
            
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h4 className="font-medium text-blue-800 mb-2">Emergency Response Time</h4>
              <p className="text-blue-700">
                Family emergency response time: {familyConfig.preferences.emergency_response_time} minutes
              </p>
            </div>
            
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <h4 className="font-medium text-green-800 mb-2">Safety Tips</h4>
              <ul className="text-green-700 text-sm space-y-1">
                <li>• Always stay with your group or instructor</li>
                <li>• Know your emergency contacts</li>
                <li>• Don&apos;t share personal information with strangers</li>
                <li>• Trust your instincts - if something feels wrong, tell an adult</li>
              </ul>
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
            <h1 className="text-2xl font-bold text-gray-900">Child Interface</h1>
            <p className="text-gray-600">Child-friendly family coordination view</p>
          </div>
          
          {/* Child Selector */}
          <div className="flex items-center space-x-4">
            <label className="text-sm font-medium text-gray-700">Select Child:</label>
            <select
              value={selectedChild}
              onChange={(e) => setSelectedChild(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
            >
              {familyConfig.children.map((child, index) => (
                <option key={index} value={child.name}>
                  {child.name} (Age {child.age})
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
              { key: "communication", label: "Communication", icon: "💬" },
              { key: "emergency", label: "Emergency", icon: "🚨" }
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
      {activeTab === "communication" && renderCommunication()}
      {activeTab === "emergency" && renderEmergency()}
    </div>
  );
}