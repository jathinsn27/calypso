"use client";

import { useState, useEffect } from "react";
import { FamilyDashboard } from "@/components/FamilyDashboard";
import { ChildInterface } from "@/components/ChildInterface";
import { ParentInterface } from "@/components/ParentInterface";
import { CoordinatorView } from "@/components/CoordinatorView";
import { SetupWizard } from "@/components/SetupWizard";
import { ScenarioTester } from "@/components/ScenarioTester";

export default function Home() {
  const [activeView, setActiveView] = useState<"setup" | "dashboard" | "child" | "parent" | "coordinator" | "scenarios">("setup");
  const [selectedMember] = useState<string | null>(null);
  const [hasFamilyConfig, setHasFamilyConfig] = useState(false);

  useEffect(() => {
    // Check if family configuration exists
    const config = localStorage.getItem('familyflow_config');
    if (config) {
      setHasFamilyConfig(true);
      setActiveView("dashboard");
    }
  }, []);

  const handleSetupComplete = () => {
    setHasFamilyConfig(true);
    setActiveView("dashboard");
  };

  const getNavigationItems = () => {
    if (!hasFamilyConfig) {
      return [
        { key: "setup", label: "🏠 Family Setup", description: "Configure your family" }
      ];
    }

    return [
      { key: "dashboard", label: "📊 Dashboard", description: "Family overview" },
      { key: "child", label: "👶 Child View", description: "Child interface" },
      { key: "parent", label: "👨‍💼 Parent View", description: "Parent interface" },
      { key: "coordinator", label: "🎯 Coordinator", description: "Coordination view" },
      { key: "scenarios", label: "🧪 Scenarios", description: "Test scenarios" }
    ];
  };

  const renderContent = () => {
    switch (activeView) {
      case "setup":
        return <SetupWizard onComplete={handleSetupComplete} />;
      case "dashboard":
        return <FamilyDashboard />;
      case "child":
        return <ChildInterface />;
      case "parent":
        return <ParentInterface selectedParent={selectedMember} />;
      case "coordinator":
        return <CoordinatorView />;
      case "scenarios":
        return <ScenarioTester />;
      default:
        return <SetupWizard onComplete={handleSetupComplete} />;
    }
  };

  const getViewTitle = () => {
    const titles = {
      setup: "Family Setup Wizard",
      dashboard: "Family Dashboard",
      child: "Child Interface",
      parent: "Parent Interface",
      coordinator: "Coordinator View",
      scenarios: "Scenario Testing"
    };
    return titles[activeView] || "FamilyFlow";
  };

  const getViewDescription = () => {
    const descriptions = {
      setup: "Configure your family for intelligent pickup coordination",
      dashboard: "Overview of family members and activities",
      child: "Child-friendly interface for communication",
      parent: "Parent interface for schedule management",
      coordinator: "Coordination and crisis management",
      scenarios: "Test progressive development scenarios"
    };
    return descriptions[activeView] || "";
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">FamilyFlow</h1>
          <p className="text-gray-600">Intelligent Family Logistics Coordination</p>
          
          {/* Setup Status */}
          {!hasFamilyConfig && (
            <div className="mt-4 bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-yellow-800">
                    Family Setup Required
                  </h3>
                  <div className="mt-2 text-sm text-yellow-700">
                    <p>
                      Complete the family setup wizard to start using FamilyFlow. This will configure your family members, schedules, and activities for intelligent pickup coordination.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </header>

        {/* Navigation */}
        {hasFamilyConfig && (
          <nav className="mb-8">
            <div className="flex flex-wrap gap-2">
              {getNavigationItems().map((item) => (
                <button
                  key={item.key}
                  onClick={() => setActiveView(item.key as any)}
                  className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                    activeView === item.key
                      ? "bg-indigo-600 text-white shadow-lg"
                      : "bg-white text-gray-700 hover:bg-gray-100 shadow-sm"
                  }`}
                  title={item.description}
                >
                  {item.label}
                </button>
              ))}
            </div>
          </nav>
        )}

        {/* View Title and Description */}
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">{getViewTitle()}</h2>
          <p className="text-gray-600">{getViewDescription()}</p>
        </div>

        {/* Main Content */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          {renderContent()}
        </div>

        {/* Quick Actions */}
        {hasFamilyConfig && (
          <div className="mt-8 text-center">
            <div className="bg-gray-50 rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">Quick Actions</h3>
              <div className="flex flex-wrap justify-center gap-4">
                <button
                  onClick={() => setActiveView("setup")}
                  className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
                >
                  🔧 Edit Family Configuration
                </button>
                <button
                  onClick={() => setActiveView("scenarios")}
                  className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
                >
                  🧪 Test Scenarios
                </button>
                <button
                  onClick={() => {
                    localStorage.removeItem('familyflow_config');
                    setHasFamilyConfig(false);
                    setActiveView("setup");
                  }}
                  className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
                >
                  🗑️ Reset Configuration
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <footer className="mt-12 text-center text-gray-500 text-sm">
          <p>FamilyFlow - Progressive Development Approach</p>
          <p className="mt-1">Week 1-6: From basic coordination to crisis management</p>
        </footer>
      </div>
    </main>
  );
}
