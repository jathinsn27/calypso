"use client";

import { useState } from "react";
import { FamilyDashboard } from "@/components/FamilyDashboard";
import { ChildInterface } from "@/components/ChildInterface";
import { ParentInterface } from "@/components/ParentInterface";
import { CoordinatorView } from "@/components/CoordinatorView";

export default function Home() {
  const [activeView, setActiveView] = useState<"dashboard" | "child" | "parent" | "coordinator">("dashboard");
  const [selectedMember] = useState<string | null>(null);

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">FamilyFlow</h1>
          <p className="text-gray-600">Intelligent Family Logistics Coordination</p>
        </header>

        {/* Navigation */}
        <nav className="mb-8">
          <div className="flex space-x-4">
            <button
              onClick={() => setActiveView("dashboard")}
              className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                activeView === "dashboard"
                  ? "bg-indigo-600 text-white"
                  : "bg-white text-gray-700 hover:bg-gray-100"
              }`}
            >
              Dashboard
            </button>
            <button
              onClick={() => setActiveView("child")}
              className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                activeView === "child"
                  ? "bg-indigo-600 text-white"
                  : "bg-white text-gray-700 hover:bg-gray-100"
              }`}
            >
              Child View
            </button>
            <button
              onClick={() => setActiveView("parent")}
              className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                activeView === "parent"
                  ? "bg-indigo-600 text-white"
                  : "bg-white text-gray-700 hover:bg-gray-100"
              }`}
            >
              Parent View
            </button>
            <button
              onClick={() => setActiveView("coordinator")}
              className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                activeView === "coordinator"
                  ? "bg-indigo-600 text-white"
                  : "bg-white text-gray-700 hover:bg-gray-100"
              }`}
            >
              Coordinator
            </button>
          </div>
        </nav>

        {/* Main Content */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          {activeView === "dashboard" && <FamilyDashboard />}
          {activeView === "child" && <ChildInterface />}
          {activeView === "parent" && <ParentInterface selectedParent={selectedMember} />}
          {activeView === "coordinator" && <CoordinatorView />}
        </div>
      </div>
    </main>
  );
}
