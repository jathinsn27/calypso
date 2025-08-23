"use client";

import { useState } from "react";

interface Parent {
  name: string;
  work_schedule: string;
  pickup_preference: string;
  work_location: string;
  availability_score: number;
}

interface Activity {
  name: string;
  day: string;
  time: string;
  location: string;
  duration: string;
  cancellation_probability: number;
  emergency_contact: string;
}

interface Child {
  name: string;
  age: number;
  activities: Activity[];
  preferred_pickup_parent: string | null;
  special_needs: string | null;
  emergency_contact: string;
}

interface FamilyConfig {
  family_id: string;
  family_name: string;
  setup_date: string;
  parents: Parent[];
  children: Child[];
  preferences: {
    coordination_time_limit: number;
    prefer_child_preferences: boolean;
    optimize_travel_time: boolean;
    emergency_response_time: number;
  };
  progressive_scenarios: Record<string, any>;
}

export function SetupWizard({ onComplete }: { onComplete?: () => void }) {
  const [currentStep, setCurrentStep] = useState(1);
  const [totalSteps] = useState(4);
  const [familyConfig, setFamilyConfig] = useState<Partial<FamilyConfig>>({
    parents: [],
    children: [],
    preferences: {
      coordination_time_limit: 3,
      prefer_child_preferences: true,
      optimize_travel_time: true,
      emergency_response_time: 2
    }
  });

  const [formData, setFormData] = useState({
    parent1Name: "",
    parent1WorkSchedule: "9-5_weekdays",
    parent1PickupPref: "anytime",
    parent1WorkLocation: "Office",
    parent2Name: "",
    parent2WorkSchedule: "flexible",
    parent2PickupPref: "anytime",
    parent2WorkLocation: "Office",
    numChildren: 1,
    children: [] as Partial<Child>[],
    currentChild: 0
  });

  const workScheduleOptions = [
    { value: "9-5_weekdays", label: "Standard 9-5 weekdays" },
    { value: "flexible", label: "Flexible hours" },
    { value: "work_from_home", label: "Work from home" },
    { value: "shift_work", label: "Shift work" },
    { value: "custom", label: "Custom schedule" }
  ];

  const pickupPreferenceOptions = [
    { value: "after_work", label: "After work only" },
    { value: "anytime", label: "Anytime (flexible)" },
    { value: "limited", label: "Limited availability" },
    { value: "emergency_only", label: "Emergency only" }
  ];

  const dayOptions = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
  ];

  const nextStep = () => {
    if (currentStep < totalSteps) {
      setCurrentStep(currentStep + 1);
    }
  };

  const prevStep = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleParent1Change = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleParent2Change = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const addChild = () => {
    const newChild: Partial<Child> = {
      name: "",
      age: 8,
      activities: [],
      preferred_pickup_parent: null,
      special_needs: null,
      emergency_contact: "911"
    };
    setFormData(prev => ({
      ...prev,
      children: [...prev.children, newChild],
      currentChild: prev.children.length
    }));
  };

  const updateChild = (index: number, field: string, value: any) => {
    setFormData(prev => ({
      ...prev,
      children: prev.children.map((child, i) => 
        i === index ? { ...child, [field]: value } : child
      )
    }));
  };

  const addActivity = (childIndex: number) => {
    const newActivity: Activity = {
      name: "",
      day: "tuesday",
      time: "16:00-17:00",
      location: "Activity Center",
      duration: "1 hour",
      cancellation_probability: 0.1,
      emergency_contact: "Coach/Instructor"
    };
    
    setFormData(prev => ({
      ...prev,
      children: prev.children.map((child, i) => 
        i === childIndex ? { 
          ...child, 
          activities: [...(child.activities || []), newActivity] 
        } : child
      )
    }));
  };

  const updateActivity = (childIndex: number, activityIndex: number, field: string, value: any) => {
    setFormData(prev => ({
      ...prev,
      children: prev.children.map((child, i) => 
        i === childIndex ? {
          ...child,
          activities: (child.activities || []).map((activity, j) => 
            j === activityIndex ? { ...activity, [field]: value } : activity
          )
        } : child
      )
    }));
  };

  const generateFamilyConfig = (): FamilyConfig => {
    const parents: Parent[] = [
      {
        name: formData.parent1Name,
        work_schedule: formData.parent1WorkSchedule,
        pickup_preference: formData.parent1PickupPref,
        work_location: formData.parent1WorkLocation,
        availability_score: formData.parent1PickupPref === "anytime" ? 8 : 5
      },
      {
        name: formData.parent2Name,
        work_schedule: formData.parent2WorkSchedule,
        pickup_preference: formData.parent2PickupPref,
        work_location: formData.parent2WorkLocation,
        availability_score: formData.parent2PickupPref === "anytime" ? 8 : 5
      }
    ];

    const children: Child[] = formData.children.map(child => ({
      name: child.name || "Unknown",
      age: child.age || 8,
      activities: child.activities || [],
      preferred_pickup_parent: child.preferred_pickup_parent,
      special_needs: child.special_needs,
      emergency_contact: child.emergency_contact || "911"
    })) as Child[];

    const familyId = `${formData.parent1Name.toLowerCase()}_${formData.parent2Name.toLowerCase()}_family`;

    const progressiveScenarios = {
      scenario_1: {
        name: "Single Activity Cancellation",
        description: "Basic coordination between two parents",
        complexity: "Basic",
        week: "1-2",
        setup: {
          type: "single_cancellation",
          child_index: 0,
          activity_index: 0,
          crisis_type: "weather_cancellation"
        }
      }
    };

    if (children.length >= 2) {
      progressiveScenarios.scenario_2 = {
        name: "Multiple Kids, Overlapping Activities",
        description: "Complex optimization between parents",
        complexity: "Moderate",
        week: "3-4",
        setup: {
          type: "overlapping_activities",
          children_involved: [0, 1],
          crisis_type: "schedule_conflict"
        }
      };
    }

    progressiveScenarios.scenario_3 = {
      name: "Parent Unavailability Crisis",
      description: "Parents must solve it between themselves",
      complexity: "Complex",
      week: "5-6",
      setup: {
        type: "parent_crisis",
        crisis_type: "parent_unavailable",
        scenarios: [
          "parent_stuck_in_meeting",
          "parent_car_broken",
          "parent_emergency_work"
        ]
      }
    };

    return {
      family_id: familyId,
      family_name: `The ${formData.parent1Name} & ${formData.parent2Name} Family`,
      setup_date: new Date().toISOString(),
      parents,
      children,
      preferences: familyConfig.preferences!,
      progressive_scenarios: progressiveScenarios
    };
  };

  const saveConfiguration = () => {
    const config = generateFamilyConfig();
    
    // In a real app, this would save to a database or API
    // For now, we'll store in localStorage and show success
    localStorage.setItem('familyflow_config', JSON.stringify(config));
    
    // Update the family config state
    setFamilyConfig(config);
    
    // Show success message
    alert(`✅ Family configuration saved!\n\nFamily: ${config.family_name}\nChildren: ${config.children.length}\nScenarios: ${Object.keys(config.progressive_scenarios).length}`);
    
    // Call onComplete callback if provided
    if (onComplete) {
      onComplete();
    }
  };

  const renderStep1 = () => (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Step 1: Parent 1 Setup</h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Parent 1 Name
          </label>
          <input
            type="text"
            value={formData.parent1Name}
            onChange={(e) => handleParent1Change("parent1Name", e.target.value)}
            placeholder="e.g., Sarah"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Work Schedule
          </label>
          <select
            value={formData.parent1WorkSchedule}
            onChange={(e) => handleParent1Change("parent1WorkSchedule", e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          >
            {workScheduleOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Pickup Preference
          </label>
          <select
            value={formData.parent1PickupPref}
            onChange={(e) => handleParent1Change("parent1PickupPref", e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          >
            {pickupPreferenceOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Work Location
          </label>
          <input
            type="text"
            value={formData.parent1WorkLocation}
            onChange={(e) => handleParent1Change("parent1WorkLocation", e.target.value)}
            placeholder="e.g., Downtown Office"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          />
        </div>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Step 2: Parent 2 Setup</h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Parent 2 Name
          </label>
          <input
            type="text"
            value={formData.parent2Name}
            onChange={(e) => handleParent2Change("parent2Name", e.target.value)}
            placeholder="e.g., Mike"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Work Schedule
          </label>
          <select
            value={formData.parent2WorkSchedule}
            onChange={(e) => handleParent2Change("parent2WorkSchedule", e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          >
            {workScheduleOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Pickup Preference
          </label>
          <select
            value={formData.parent2PickupPref}
            onChange={(e) => handleParent2Change("parent2PickupPref", e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          >
            {pickupPreferenceOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Work Location
          </label>
          <input
            type="text"
            value={formData.parent2WorkLocation}
            onChange={(e) => handleParent2Change("parent2WorkLocation", e.target.value)}
            placeholder="e.g., Home Office"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          />
        </div>
      </div>
    </div>
  );

  const renderStep3 = () => (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Step 3: Children & Activities Setup</h2>
      
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <label className="block text-sm font-medium text-gray-700">
            Number of Children
          </label>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setFormData(prev => ({ ...prev, numChildren: Math.max(1, prev.numChildren - 1) }))}
              className="px-3 py-1 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300"
            >
              -
            </button>
            <span className="px-4 py-1 bg-gray-100 rounded-lg min-w-[3rem] text-center">
              {formData.numChildren}
            </span>
            <button
              onClick={() => setFormData(prev => ({ ...prev, numChildren: Math.min(4, prev.numChildren + 1) }))}
              className="px-3 py-1 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300"
            >
              +
            </button>
          </div>
        </div>

        {Array.from({ length: formData.numChildren }, (_, index) => {
          const child = formData.children[index] || {};
          return (
            <div key={index} className="border border-gray-200 rounded-lg p-4 space-y-4">
              <h3 className="text-lg font-semibold text-gray-800">Child {index + 1}</h3>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Name
                  </label>
                  <input
                    type="text"
                    value={child.name || ""}
                    onChange={(e) => updateChild(index, "name", e.target.value)}
                    placeholder="e.g., Emma"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Age
                  </label>
                  <input
                    type="number"
                    value={child.age || 8}
                    onChange={(e) => updateChild(index, "age", parseInt(e.target.value))}
                    min="3"
                    max="18"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Preferred Pickup Parent
                </label>
                <select
                  value={child.preferred_pickup_parent || ""}
                  onChange={(e) => updateChild(index, "preferred_pickup_parent", e.target.value || null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
                >
                  <option value="">No preference</option>
                  <option value={formData.parent1Name}>{formData.parent1Name}</option>
                  <option value={formData.parent2Name}>{formData.parent2Name}</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Special Considerations
                </label>
                <input
                  type="text"
                  value={child.special_needs || ""}
                  onChange={(e) => updateChild(index, "special_needs", e.target.value)}
                  placeholder="Allergies, medical needs, etc. (optional)"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
                />
              </div>

              {/* Activities Section */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="text-md font-medium text-gray-700">Activities</h4>
                  <button
                    onClick={() => addActivity(index)}
                    className="px-3 py-1 bg-green-500 text-white rounded-lg hover:bg-green-600 text-sm"
                  >
                    + Add Activity
                  </button>
                </div>
                
                {(child.activities || []).map((activity, activityIndex) => (
                  <div key={activityIndex} className="border border-gray-200 rounded-lg p-3 space-y-3">
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1">
                          Activity Name
                        </label>
                        <input
                          type="text"
                          value={activity.name}
                          onChange={(e) => updateActivity(index, activityIndex, "name", e.target.value)}
                          placeholder="e.g., Soccer"
                          className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-indigo-500 text-gray-900"
                        />
                      </div>
                      
                      <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1">
                          Day
                        </label>
                        <select
                          value={activity.day}
                          onChange={(e) => updateActivity(index, activityIndex, "day", e.target.value)}
                          className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-indigo-500 text-gray-900"
                        >
                          {dayOptions.map(day => (
                            <option key={day} value={day.toLowerCase()}>
                              {day}
                            </option>
                          ))}
                        </select>
                      </div>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1">
                          Time
                        </label>
                        <input
                          type="text"
                          value={activity.time}
                          onChange={(e) => updateActivity(index, activityIndex, "time", e.target.value)}
                          placeholder="e.g., 16:00-17:00"
                          className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-indigo-500 text-gray-900"
                        />
                      </div>
                      
                      <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1">
                          Location
                        </label>
                        <input
                          type="text"
                          value={activity.location}
                          onChange={(e) => updateActivity(index, activityIndex, "location", e.target.value)}
                          placeholder="e.g., Community Park"
                          className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-indigo-500 text-gray-900"
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  const renderStep4 = () => {
    const config = generateFamilyConfig();
    
    return (
      <div className="space-y-6">
        <h2 className="text-2xl font-bold text-gray-900">Step 4: Review & Save Configuration</h2>
        
        <div className="bg-gray-50 rounded-lg p-6 space-y-4">
          <h3 className="text-lg font-semibold text-gray-800">Family Summary</h3>
          
          <div>
            <h4 className="font-medium text-gray-700">Family Name</h4>
            <p className="text-gray-900">{config.family_name}</p>
          </div>
          
          <div>
            <h4 className="font-medium text-gray-700">Parents</h4>
            <div className="space-y-2">
              {config.parents.map((parent, index) => (
                <div key={index} className="text-sm">
                  <span className="font-medium">{parent.name}</span>: {parent.work_schedule} schedule, 
                  {parent.pickup_preference} pickup, {parent.work_location}
                </div>
              ))}
            </div>
          </div>
          
          <div>
            <h4 className="font-medium text-gray-700">Children</h4>
            <div className="space-y-2">
              {config.children.map((child, index) => (
                <div key={index} className="text-sm">
                  <span className="font-medium">{child.name}</span> (age {child.age})
                  {child.activities.length > 0 && (
                    <div className="ml-4 text-gray-600">
                      Activities: {child.activities.map(a => a.name).join(", ")}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
          
          <div>
            <h4 className="font-medium text-gray-700">Progressive Development Path</h4>
            <div className="space-y-1">
              {Object.entries(config.progressive_scenarios).map(([key, scenario]) => (
                <div key={key} className="text-sm text-gray-600">
                  • Week {scenario.week}: {scenario.name} ({scenario.complexity})
                </div>
              ))}
            </div>
          </div>
        </div>
        
        <div className="flex justify-center">
          <button
            onClick={saveConfiguration}
            className="px-8 py-3 bg-green-500 text-white font-semibold rounded-lg hover:bg-green-600 transition-colors"
          >
            ✅ Save Family Configuration
          </button>
        </div>
      </div>
    );
  };

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return renderStep1();
      case 2:
        return renderStep2();
      case 3:
        return renderStep3();
      case 4:
        return renderStep4();
      default:
        return null;
    }
  };

  const getStepTitle = () => {
    const titles = [
      "Parent 1 Setup",
      "Parent 2 Setup", 
      "Children & Activities",
      "Review & Save"
    ];
    return titles[currentStep - 1] || "";
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">FamilyFlow Setup Wizard</h1>
        <p className="text-gray-600">Configure your family for intelligent pickup coordination</p>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">
            Step {currentStep} of {totalSteps}: {getStepTitle()}
          </span>
          <span className="text-sm text-gray-500">
            {Math.round((currentStep / totalSteps) * 100)}% Complete
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div 
            className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
            style={{ width: `${(currentStep / totalSteps) * 100}%` }}
          ></div>
        </div>
      </div>

      {/* Step Content */}
      <div className="bg-white rounded-xl shadow-lg p-8">
        {renderStepContent()}
      </div>

      {/* Navigation */}
      <div className="flex justify-between mt-8">
        <button
          onClick={prevStep}
          disabled={currentStep === 1}
          className={`px-6 py-3 rounded-lg font-medium transition-colors ${
            currentStep === 1
              ? "bg-gray-300 text-gray-500 cursor-not-allowed"
              : "bg-gray-200 text-gray-700 hover:bg-gray-300"
          }`}
        >
          ← Previous
        </button>
        
        <button
          onClick={nextStep}
          disabled={currentStep === totalSteps}
          className={`px-6 py-3 rounded-lg font-medium transition-colors ${
            currentStep === totalSteps
              ? "bg-gray-300 text-gray-500 cursor-not-allowed"
              : "bg-indigo-600 text-white hover:bg-indigo-700"
          }`}
        >
          {currentStep === totalSteps ? "Complete" : "Next →"}
        </button>
      </div>
    </div>
  );
}
