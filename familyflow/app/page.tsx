"use client";

import { useState, useEffect } from "react";
import { SetupWizard } from "../components/SetupWizard";
import { FamilyDashboard } from "../components/FamilyDashboard";
import { ChildInterface } from "../components/ChildInterface";
import { ParentInterface } from "../components/ParentInterface";
import { CoordinatorView } from "../components/CoordinatorView";
import { ScenarioTester } from "../components/ScenarioTester";

// Main application view types
type AppView = "setup" | "dashboard" | "child" | "parent" | "coordinator" | "scenarios";

export default function Home() {
  // Setup wizard is the main entry point
  const [currentView, setCurrentView] = useState<AppView>("setup");
  const [familyConfig, setFamilyConfig] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing family configuration on app start
  useEffect(() => {
    const savedConfig = localStorage.getItem('familyflow_config');
    if (savedConfig) {
      try {
        const config = JSON.parse(savedConfig);
        setFamilyConfig(config);
        setCurrentView("dashboard");
      } catch (error) {
        console.error("Error loading family config:", error);
        localStorage.removeItem('familyflow_config');
      }
    }
    setIsLoading(false);
  }, []);

  // Handle setup completion - this is the main flow
  const handleSetupComplete = (config: any) => {
    setFamilyConfig(config);
    setCurrentView("dashboard");
    // Save to localStorage for persistence
    localStorage.setItem('familyflow_config', JSON.stringify(config));
  };

  // Handle navigation between views
  const navigateTo = (view: AppView) => {
    setCurrentView(view);
  };

  // Reset family configuration and return to setup
  const resetFamilyConfig = () => {
    setFamilyConfig(null);
    setCurrentView("setup");
    localStorage.removeItem('familyflow_config');
  };

  // Loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-indigo-600 mx-auto mb-4"></div>
          <h2 className="text-xl font-semibold text-gray-700">Loading FamilyFlow...</h2>
          <p className="text-gray-500">Preparing your family coordination system</p>
        </div>
      </div>
    );
  }

  // Main application render
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-indigo-600">🏠 FamilyFlow</h1>
              <span className="ml-2 text-sm text-gray-500">Family Coordination System</span>
            </div>
            
            {/* Navigation - only show when family is configured */}
            {familyConfig && (
              <nav className="flex space-x-4">
                <button
                  onClick={() => navigateTo("dashboard")}
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    currentView === "dashboard"
                      ? "bg-indigo-100 text-indigo-700"
                      : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
                  }`}
                >
                  📊 Dashboard
                </button>
                <button
                  onClick={() => navigateTo("child")}
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    currentView === "child"
                      ? "bg-indigo-100 text-indigo-700"
                      : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
                  }`}
                >
                  👶 Child View
                </button>
                <button
                  onClick={() => navigateTo("parent")}
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    currentView === "parent"
                      ? "bg-indigo-100 text-indigo-700"
                      : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
                  }`}
                >
                  👨‍💼 Parent View
                </button>
                <button
                  onClick={() => navigateTo("coordinator")}
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    currentView === "coordinator"
                      ? "bg-indigo-100 text-indigo-700"
                      : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
                  }`}
                >
                  🎯 Coordinator
                </button>
                <button
                  onClick={() => navigateTo("scenarios")}
                  className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    currentView === "scenarios"
                      ? "bg-indigo-100 text-indigo-700"
                      : "text-gray-500 hover:text-gray-700 hover:bg-gray-100"
                  }`}
                >
                  🧪 Scenarios
                </button>
              </nav>
            )}

            {/* User actions */}
            <div className="flex items-center space-x-3">
              {familyConfig && (
                <button
                  onClick={resetFamilyConfig}
                  className="px-3 py-2 text-sm text-red-600 hover:text-red-700 hover:bg-red-50 rounded-md transition-colors"
                >
                  🔄 Reset Family
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {currentView === "setup" && (
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Welcome to FamilyFlow! 🏠
            </h2>
            <p className="text-xl text-gray-600 mb-8">
              Let's set up your family coordination system. This will only take a few minutes.
            </p>
          </div>
        )}

        {/* Render current view */}
        {currentView === "setup" && (
          <SetupWizard onComplete={handleSetupComplete} />
        )}
        
        {currentView === "dashboard" && familyConfig && (
          <FamilyDashboard familyConfig={familyConfig} />
        )}
        
        {currentView === "child" && familyConfig && (
          <ChildInterface familyConfig={familyConfig} />
        )}
        
        {currentView === "parent" && familyConfig && (
          <ParentInterface familyConfig={familyConfig} />
        )}
        
        {currentView === "coordinator" && familyConfig && (
          <CoordinatorView familyConfig={familyConfig} />
        )}
        
        {currentView === "scenarios" && familyConfig && (
          <ScenarioTester familyConfig={familyConfig} />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center text-gray-500">
            <p>FamilyFlow - Making family coordination simple and efficient</p>
            <p className="mt-2 text-sm">
              Built with Next.js, TypeScript, and Tailwind CSS
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
