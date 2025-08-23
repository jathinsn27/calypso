"use client";

import { useState } from "react";

interface FamilyMember {
  id: string;
  name: string;
  role: "parent" | "child";
  status: "available" | "busy" | "in-transit";
  currentLocation?: string;
}

interface Activity {
  id: string;
  childName: string;
  activityName: string;
  time: string;
  location: string;
  status: "scheduled" | "cancelled" | "delayed" | "completed";
  assignedPickup?: string;
}

export function FamilyDashboard() {
  const [familyMembers] = useState<FamilyMember[]>([
    { id: "1", name: "Mom", role: "parent", status: "available" },
    { id: "2", name: "Dad", role: "parent", status: "busy" },
    { id: "3", name: "Maya", role: "child", status: "available", currentLocation: "School" },
    { id: "4", name: "Alex", role: "child", status: "available", currentLocation: "Soccer Field" },
  ]);

  const [todayActivities] = useState<Activity[]>([
    {
      id: "1",
      childName: "Maya",
      activityName: "Soccer Practice",
      time: "3:30 PM",
      location: "City Sports Complex",
      status: "scheduled",
      assignedPickup: "Dad",
    },
    {
      id: "2",
      childName: "Alex",
      activityName: "Music Lesson",
      time: "4:00 PM",
      location: "Music Academy",
      status: "scheduled",
      assignedPickup: "Mom",
    },
  ]);

  const [recentEvents] = useState([
    { time: "2:45 PM", event: "Maya&apos;s soccer practice cancelled", status: "resolved" },
    { time: "2:47 PM", event: "Coordinator checking parent availability", status: "processing" },
    { time: "2:48 PM", event: "Dad assigned for early pickup", status: "confirmed" },
  ]);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Family Dashboard</h2>

      {/* Family Members Status */}
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Family Members</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {familyMembers.map((member) => (
            <div key={member.id} className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium">{member.name}</span>
                <span className={`text-xs px-2 py-1 rounded-full ${
                  member.role === "parent" ? "bg-blue-100 text-blue-700" : "bg-green-100 text-green-700"
                }`}>
                  {member.role}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${
                  member.status === "available" ? "bg-green-500" :
                  member.status === "busy" ? "bg-red-500" : "bg-yellow-500"
                }`} />
                <span className="text-sm text-gray-600 capitalize">{member.status}</span>
              </div>
              {member.currentLocation && (
                <p className="text-xs text-gray-500 mt-2">📍 {member.currentLocation}</p>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Today&apos;s Activities */}
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Today&apos;s Activities</h3>
        <div className="space-y-3">
          {todayActivities.map((activity) => (
            <div key={activity.id} className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">{activity.childName} - {activity.activityName}</p>
                  <p className="text-sm text-gray-600">
                    🕐 {activity.time} | 📍 {activity.location}
                  </p>
                </div>
                <div className="text-right">
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    activity.status === "scheduled" ? "bg-blue-100 text-blue-700" :
                    activity.status === "cancelled" ? "bg-red-100 text-red-700" :
                    activity.status === "delayed" ? "bg-yellow-100 text-yellow-700" :
                    "bg-green-100 text-green-700"
                  }`}>
                    {activity.status}
                  </span>
                  {activity.assignedPickup && (
                    <p className="text-sm text-gray-600 mt-1">
                      Pickup: {activity.assignedPickup}
                    </p>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Coordination Events */}
      <div className="bg-gray-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Recent Coordination Events</h3>
        <div className="space-y-2">
          {recentEvents.map((event, index) => (
            <div key={index} className="flex items-center space-x-4 py-2 border-b last:border-0">
              <span className="text-sm text-gray-500 w-20">{event.time}</span>
              <span className="flex-1 text-sm">{event.event}</span>
              <span className={`text-xs px-2 py-1 rounded-full ${
                event.status === "resolved" ? "bg-green-100 text-green-700" :
                event.status === "processing" ? "bg-yellow-100 text-yellow-700" :
                "bg-blue-100 text-blue-700"
              }`}>
                {event.status}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}