"use client";

import { useState } from "react";

interface CoordinationEvent {
  id: string;
  type: string;
  trigger: string;
  status: "pending" | "processing" | "resolved" | "failed";
  details: string;
  timestamp: string;
}

interface AgentStatus {
  name: string;
  type: string;
  status: "active" | "idle" | "processing";
  lastActivity: string;
}

export function CoordinatorView() {
  const [events] = useState<CoordinationEvent[]>([
    {
      id: "1",
      type: "Schedule Change",
      trigger: "Maya - Soccer cancelled",
      status: "resolved",
      details: "Successfully reassigned pickup to Dad",
      timestamp: "2:48 PM",
    },
    {
      id: "2",
      type: "Availability Check",
      trigger: "System - Regular check",
      status: "processing",
      details: "Querying parent agents for afternoon availability",
      timestamp: "3:00 PM",
    },
  ]);

  const [agentStatuses] = useState<AgentStatus[]>([
    { name: "Child Agent - Maya", type: "child", status: "active", lastActivity: "Reported cancellation" },
    { name: "Child Agent - Alex", type: "child", status: "idle", lastActivity: "No recent activity" },
    { name: "Parent Agent - Mom", type: "parent", status: "active", lastActivity: "Updated availability" },
    { name: "Parent Agent - Dad", type: "parent", status: "processing", lastActivity: "Accepting pickup" },
    { name: "Coordinator", type: "system", status: "active", lastActivity: "Processing requests" },
  ]);

  const [decisionLog] = useState([
    {
      time: "2:45 PM",
      decision: "Detected Maya's soccer cancellation",
      reasoning: "Child agent reported activity status change",
    },
    {
      time: "2:46 PM",
      decision: "Query parent availability",
      reasoning: "Need immediate pickup solution for cancelled activity",
    },
    {
      time: "2:47 PM",
      decision: "Selected Dad for pickup",
      reasoning: "Dad available (85% score), Mom in meeting (20% score)",
    },
    {
      time: "2:48 PM",
      decision: "Confirmed and notified all parties",
      reasoning: "Dad accepted, all calendars updated",
    },
  ]);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Coordinator Dashboard</h2>

      {/* System Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-sm font-medium text-gray-500 mb-2">Active Coordinations</h3>
          <p className="text-3xl font-bold text-indigo-600">2</p>
          <p className="text-sm text-gray-600 mt-1">Processing now</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-sm font-medium text-gray-500 mb-2">Success Rate</h3>
          <p className="text-3xl font-bold text-green-600">95%</p>
          <p className="text-sm text-gray-600 mt-1">Last 30 days</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-sm font-medium text-gray-500 mb-2">Avg Response Time</h3>
          <p className="text-3xl font-bold text-blue-600">2.3m</p>
          <p className="text-sm text-gray-600 mt-1">To resolution</p>
        </div>
      </div>

      {/* Agent Status */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Agent Status</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {agentStatuses.map((agent, index) => (
            <div key={index} className="border rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium text-sm">{agent.name}</span>
                <div className={`w-2 h-2 rounded-full ${
                  agent.status === "active" ? "bg-green-500" :
                  agent.status === "processing" ? "bg-yellow-500" :
                  "bg-gray-400"
                }`} />
              </div>
              <p className="text-xs text-gray-600">{agent.lastActivity}</p>
              <span className={`text-xs px-2 py-1 rounded-full mt-2 inline-block ${
                agent.type === "child" ? "bg-green-100 text-green-700" :
                agent.type === "parent" ? "bg-blue-100 text-blue-700" :
                "bg-purple-100 text-purple-700"
              }`}>
                {agent.type}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Coordination Events */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Coordination Events</h3>
        <div className="space-y-3">
          {events.map((event) => (
            <div key={event.id} className="border rounded-lg p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-medium">{event.type}</p>
                  <p className="text-sm text-gray-600">{event.trigger}</p>
                  <p className="text-sm text-gray-500 mt-1">{event.details}</p>
                </div>
                <div className="text-right">
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    event.status === "resolved" ? "bg-green-100 text-green-700" :
                    event.status === "processing" ? "bg-yellow-100 text-yellow-700" :
                    event.status === "failed" ? "bg-red-100 text-red-700" :
                    "bg-gray-100 text-gray-700"
                  }`}>
                    {event.status}
                  </span>
                  <p className="text-xs text-gray-500 mt-1">{event.timestamp}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Decision Log */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Decision Log</h3>
        <div className="space-y-3">
          {decisionLog.map((log, index) => (
            <div key={index} className="flex space-x-4 py-3 border-b last:border-0">
              <span className="text-sm text-gray-500 w-20">{log.time}</span>
              <div className="flex-1">
                <p className="font-medium text-sm">{log.decision}</p>
                <p className="text-xs text-gray-600 mt-1">Reasoning: {log.reasoning}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}