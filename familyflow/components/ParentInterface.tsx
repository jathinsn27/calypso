"use client";

import { useState } from "react";

interface ParentInterfaceProps {
  selectedParent?: string | null;
}

export function ParentInterface({ selectedParent }: ParentInterfaceProps) {
  const parentName = selectedParent || "Mom";
  
  const [availability, setAvailability] = useState({
    status: "available",
    until: "5:00 PM",
  });

  const [schedule] = useState([
    { time: "9:00 AM", event: "Team Meeting", type: "work", canInterrupt: false },
    { time: "2:00 PM", event: "Client Call", type: "work", canInterrupt: true },
    { time: "3:30 PM", event: "Available for pickups", type: "available", canInterrupt: true },
    { time: "4:00 PM", event: "Alex Music Lesson Pickup", type: "pickup", canInterrupt: false },
  ]);

  const [pickupRequests] = useState([
    {
      id: "1",
      child: "Maya",
      activity: "Soccer Practice (Cancelled)",
      time: "3:30 PM",
      location: "City Sports Complex",
      urgency: "high",
      status: "pending",
    },
  ]);

  const [notifications] = useState([
            { time: "2:45 PM", message: "Maya&apos;s soccer practice cancelled", type: "alert" },
    { time: "2:48 PM", message: "Coordinator requesting availability check", type: "query" },
            { time: "2:50 PM", message: "You&apos;ve been assigned for Maya&apos;s pickup", type: "assignment" },
  ]);

  const handleAvailabilityChange = (newStatus: string) => {
    setAvailability({ ...availability, status: newStatus });
  };

  const handlePickupResponse = (requestId: string, response: "accept" | "decline") => {
    console.log(`Pickup ${requestId} ${response}ed`);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Parent Interface - {parentName}</h2>

      {/* Availability Status */}
      <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
        <h3 className="text-lg font-semibold mb-4">Current Availability</h3>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className={`w-4 h-4 rounded-full ${
              availability.status === "available" ? "bg-green-500" :
              availability.status === "busy" ? "bg-red-500" : "bg-yellow-500"
            }`} />
            <span className="font-medium capitalize">{availability.status}</span>
            <span className="text-gray-600">until {availability.until}</span>
          </div>
          <div className="space-x-2">
            <button
              onClick={() => handleAvailabilityChange("available")}
              className="px-4 py-2 bg-green-100 text-green-700 rounded-lg hover:bg-green-200 transition-colors"
            >
              Available
            </button>
            <button
              onClick={() => handleAvailabilityChange("busy")}
              className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors"
            >
              Busy
            </button>
            <button
              onClick={() => handleAvailabilityChange("driving")}
              className="px-4 py-2 bg-yellow-100 text-yellow-700 rounded-lg hover:bg-yellow-200 transition-colors"
            >
              Driving
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Today&apos;s Schedule */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-lg font-semibold mb-4">Today&apos;s Schedule</h3>
          <div className="space-y-3">
            {schedule.map((item, index) => (
              <div key={index} className="flex items-center justify-between py-2 border-b last:border-0">
                <div>
                  <p className="font-medium">{item.event}</p>
                  <p className="text-sm text-gray-600">{item.time}</p>
                </div>
                <div className="flex items-center space-x-2">
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    item.type === "work" ? "bg-blue-100 text-blue-700" :
                    item.type === "pickup" ? "bg-green-100 text-green-700" :
                    "bg-gray-100 text-gray-700"
                  }`}>
                    {item.type}
                  </span>
                  {item.canInterrupt && (
                    <span className="text-xs text-gray-500">Can reschedule</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Pickup Requests */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-lg font-semibold mb-4">Pickup Requests</h3>
          <div className="space-y-3">
            {pickupRequests.map((request) => (
              <div key={request.id} className="border rounded-lg p-4">
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <p className="font-medium">{request.child}</p>
                    <p className="text-sm text-gray-600">{request.activity}</p>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    request.urgency === "high" ? "bg-red-100 text-red-700" :
                    "bg-yellow-100 text-yellow-700"
                  }`}>
                    {request.urgency} priority
                  </span>
                </div>
                <p className="text-sm text-gray-600 mb-3">
                  🕐 {request.time} | 📍 {request.location}
                </p>
                {request.status === "pending" && (
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handlePickupResponse(request.id, "accept")}
                      className="flex-1 px-3 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
                    >
                      Accept
                    </button>
                    <button
                      onClick={() => handlePickupResponse(request.id, "decline")}
                      className="flex-1 px-3 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
                    >
                      Decline
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Notifications */}
      <div className="bg-white rounded-lg shadow-lg p-6 mt-6">
        <h3 className="text-lg font-semibold mb-4">Recent Notifications</h3>
        <div className="space-y-2">
          {notifications.map((notif, index) => (
            <div key={index} className="flex items-center space-x-4 py-2 border-b last:border-0">
              <span className="text-sm text-gray-500 w-20">{notif.time}</span>
              <div className={`w-2 h-2 rounded-full ${
                notif.type === "alert" ? "bg-red-500" :
                notif.type === "query" ? "bg-yellow-500" :
                "bg-blue-500"
              }`} />
              <span className="flex-1 text-sm">{notif.message}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}