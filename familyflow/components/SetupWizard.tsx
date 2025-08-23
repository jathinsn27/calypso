"use client";

import { useState } from "react";

// Types for form data
interface FamilySetupData {
  parent1Name: string;
  parent1WorkSchedule: string;
  parent1PickupPref: string;
  parent1WorkLocation: string;
  parent2Name: string;
  parent2WorkSchedule: string;
  parent2PickupPref: string;
  parent2WorkLocation: string;
  numChildren: number;
  children: Array<{
    name: string;
    age: number;
    activities: Array<{
      name: string;
      day: string;
      time: string;
      location: string;
    }>;
    preferred_pickup_parent: string | null;
    special_needs: string | null;
  }>;
  currentChild: number;
}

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

interface SetupWizardProps {
  onComplete: (config: FamilyConfig) => void;
}

// Constants
const WORK_SCHEDULE_OPTIONS = [
  { value: "9-5_weekdays", label: "9 AM - 5 PM Weekdays" },
  { value: "flexible", label: "Flexible Schedule" },
  { value: "work_from_home", label: "Work from Home" },
  { value: "shift_work", label: "Shift Work" },
  { value: "custom", label: "Custom Schedule" }
];

const PICKUP_PREFERENCE_OPTIONS = [
  { value: "after_work", label: "After Work Hours" },
  { value: "anytime", label: "Anytime Available" },
  { value: "limited", label: "Limited Availability" },
  { value: "emergency_only", label: "Emergency Only" }
];

const DAY_OPTIONS = [
  "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
];

export function SetupWizard({ onComplete }: SetupWizardProps) {
  const [currentStep, setCurrentStep] = useState(1);
  const [totalSteps] = useState(4);
  const [familyConfig, setFamilyConfig] = useState<Partial<FamilyConfig>>({});
  const [formData, setFormData] = useState<FamilySetupData>({
    parent1Name: "",
    parent1WorkSchedule: "9-5_weekdays",
    parent1PickupPref: "after_work",
    parent1WorkLocation: "",
    parent2Name: "",
    parent2WorkSchedule: "flexible",
    parent2PickupPref: "anytime",
    parent2WorkLocation: "",
    numChildren: 1,
    children: [
      {
        name: "",
        age: 8,
        activities: [],
        preferred_pickup_parent: null,
        special_needs: null
      }
    ],
    currentChild: 0
  });

  // Navigation functions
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

  // Form handling functions
  const handleParent1Change = (field: keyof FamilySetupData, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleParent2Change = (field: keyof FamilySetupData, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleChildChange = (index: number, field: string, value: any) => {
    setFormData(prev => ({
      ...prev,
      children: prev.children.map((child, i) =>
        i === index ? { ...child, [field]: value } : child
      )
    }));
  };

  const addChild = () => {
    setFormData(prev => ({
      ...prev,
      numChildren: prev.numChildren + 1,
      children: [
        ...prev.children,
        {
          name: "",
          age: 8,
          activities: [],
          preferred_pickup_parent: null,
          special_needs: null
        }
      ]
    }));
  };

  const removeChild = (index: number) => {
    if (formData.numChildren > 1) {
      setFormData(prev => ({
        ...prev,
        numChildren: prev.numChildren - 1,
        children: prev.children.filter((_, i) => i !== index)
      }));
    }
  };

  const addActivity = (childIndex: number) => {
    if (formData.children[childIndex].activities.length < 3) {
      setFormData(prev => ({
        ...prev,
        children: prev.children.map((child, i) =>
          i === childIndex
            ? {
                ...child,
                activities: [
                  ...child.activities,
                  { name: "", day: "Monday", time: "", location: "" }
                ]
              }
            : child
        )
      }));
    }
  };

  const removeActivity = (childIndex: number, activityIndex: number) => {
    setFormData(prev => ({
      ...prev,
      children: prev.children.map((child, i) =>
        i === childIndex
          ? {
              ...child,
              activities: child.activities.filter((_, ai) => ai !== activityIndex)
            }
          : child
      )
    }));
  };

  const updateActivity = (childIndex: number, activityIndex: number, field: string, value: string) => {
    setFormData(prev => ({
      ...prev,
      children: prev.children.map((child, i) =>
        i === childIndex
          ? {
              ...child,
              activities: child.activities.map((activity, ai) =>
                ai === activityIndex
                  ? { ...activity, [field]: value }
                  : activity
              )
            }
          : child
      )
    }));
  };

  // Generate family configuration
  const generateFamilyConfig = (): FamilyConfig => {
    const familyId = `${formData.parent1Name.toLowerCase()}_${formData.parent2Name.toLowerCase()}_family`;
    
    return {
      family_id: familyId,
      family_name: `The ${formData.parent1Name} & ${formData.parent2Name} Family`,
      setup_date: new Date().toISOString(),
      parents: [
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
      ],
      children: formData.children.map(child => ({
        name: child.name,
        age: child.age,
        activities: child.activities.map(activity => ({
          name: activity.name,
          day: activity.day,
          time: activity.time,
          location: activity.location,
          duration: "1 hour",
          cancellation_probability: 0.1,
          emergency_contact: "Coach/Instructor"
        })),
        preferred_pickup_parent: child.preferred_pickup_parent,
        special_needs: child.special_needs,
        emergency_contact: "911"
      })),
      preferences: {
        coordination_time_limit: 3,
        prefer_child_preferences: true,
        optimize_travel_time: true,
        emergency_response_time: 2
      },
      progressive_scenarios: {
        "scenario_1_2": {
          name: "Single Activity Cancellation",
          description: "Basic coordination between two parents when one activity is cancelled",
          complexity: "Basic",
          week: "1-2",
          setup: {
            type: "single_cancellation",
            child_index: 0,
            activity_index: 0,
            crisis_type: "weather_cancellation"
          }
        },
        "scenario_3_4": {
          name: "Multiple Children Coordination",
          description: "Complex optimization when multiple children have overlapping activities",
          complexity: "Moderate",
          week: "3-4",
          setup: {
            type: "multi_child",
            children_involved: [0, 1],
            crisis_type: "schedule_conflict"
          }
        },
        "scenario_5_6": {
          name: "Parent Unavailability Crisis",
          description: "Emergency coordination when one parent becomes unavailable",
          complexity: "Complex",
          week: "5-6",
          setup: {
            type: "crisis_management",
            crisis_type: "parent_unavailable",
            scenarios: [
              "parent_stuck_in_meeting",
              "parent_car_broken",
              "parent_emergency_work"
            ]
          }
        }
      }
    };
  };

  // Save configuration
  const saveConfiguration = () => {
    const config = generateFamilyConfig();
    setFamilyConfig(config);
    
    // Show success message
    alert(
      `✅ Family configuration saved!\n\n` +
      `Family: ${config.family_name}\n` +
      `Children: ${config.children.length}\n` +
      `Scenarios: ${Object.keys(config.progressive_scenarios).length}`
    );
    
    // Call completion callback
    onComplete(config);
  };

  // Render step content
  const renderStep1 = () => (
    <div className="space-y-6">
      <h3 className="text-xl font-semibold text-gray-900">Parent 1 Setup</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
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
            {WORK_SCHEDULE_OPTIONS.map(option => (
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
            {PICKUP_PREFERENCE_OPTIONS.map(option => (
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
      <h3 className="text-xl font-semibold text-gray-900">Parent 2 Setup</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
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
            {WORK_SCHEDULE_OPTIONS.map(option => (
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
            {PICKUP_PREFERENCE_OPTIONS.map(option => (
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
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
          />
        </div>
      </div>
    </div>
  );

  const renderStep3 = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-xl font-semibold text-gray-900">Children & Activities</h3>
        <button
          type="button"
          onClick={addChild}
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
        >
          + Add Child
        </button>
      </div>
      
      {formData.children.map((child, index) => (
        <div key={index} className="border border-gray-200 rounded-lg p-6 space-y-4">
          <div className="flex justify-between items-center">
            <h4 className="text-lg font-medium text-gray-900">Child {index + 1}</h4>
            {formData.numChildren > 1 && (
              <button
                type="button"
                onClick={() => removeChild(index)}
                className="text-red-600 hover:text-red-700 text-sm"
              >
                Remove
              </button>
            )}
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Name
              </label>
              <input
                type="text"
                value={child.name || ""}
                onChange={(e) => handleChildChange(index, "name", e.target.value)}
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
                onChange={(e) => handleChildChange(index, "age", parseInt(e.target.value))}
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
              onChange={(e) => handleChildChange(index, "preferred_pickup_parent", e.target.value || null)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
            >
              <option value="">No preference</option>
              <option value={formData.parent1Name}>{formData.parent1Name}</option>
              <option value={formData.parent2Name}>{formData.parent2Name}</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Special Needs (Optional)
            </label>
            <input
              type="text"
              value={child.special_needs || ""}
              onChange={(e) => handleChildChange(index, "special_needs", e.target.value)}
              placeholder="Allergies, medical needs, etc. (optional)"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900"
            />
          </div>
          
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <h5 className="text-md font-medium text-gray-800">Activities</h5>
              {child.activities.length < 3 && (
                <button
                  type="button"
                  onClick={() => addActivity(index)}
                  className="px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700 transition-colors"
                >
                  + Add Activity
                </button>
              )}
            </div>
            
            {child.activities.map((activity, activityIndex) => (
              <div key={activityIndex} className="border border-gray-200 rounded p-4 space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-700">Activity {activityIndex + 1}</span>
                  <button
                    type="button"
                    onClick={() => removeActivity(index, activityIndex)}
                    className="text-red-600 hover:text-red-700 text-sm"
                  >
                    Remove
                  </button>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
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
                      {DAY_OPTIONS.map(day => (
                        <option key={day} value={day}>{day}</option>
                      ))}
                    </select>
                  </div>
                  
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
      ))}
    </div>
  );

  const renderStep4 = () => (
    <div className="space-y-6">
      <h3 className="text-xl font-semibold text-gray-900">Review & Save Configuration</h3>
      
      <div className="bg-gray-50 rounded-lg p-6 space-y-4">
        <div>
          <h4 className="font-medium text-gray-900 mb-2">Family Summary</h4>
          <p className="text-gray-600">
            <strong>Family Name:</strong> The {formData.parent1Name} & {formData.parent2Name} Family
          </p>
          <p className="text-gray-600">
            <strong>Parents:</strong> {formData.parent1Name} & {formData.parent2Name}
          </p>
          <p className="text-gray-600">
            <strong>Children:</strong> {formData.numChildren}
          </p>
          <p className="text-gray-600">
            <strong>Total Activities:</strong> {formData.children.reduce((sum, child) => sum + child.activities.length, 0)}
          </p>
        </div>
        
        <div>
          <h4 className="font-medium text-gray-900 mb-2">Progressive Scenarios</h4>
          <ul className="text-gray-600 space-y-1">
            <li>• Week 1-2: Single Activity Cancellation (Basic)</li>
            <li>• Week 3-4: Multiple Children Coordination (Moderate)</li>
            <li>• Week 5-6: Crisis Management (Complex)</li>
          </ul>
        </div>
        
        <div className="bg-blue-50 border border-blue-200 rounded p-4">
          <p className="text-blue-800 text-sm">
            <strong>Ready to save!</strong> Your family configuration will be saved and you'll be taken to the dashboard.
          </p>
        </div>
      </div>
    </div>
  );

  // Render current step content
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
        return renderStep1();
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">Family Setup Wizard</h2>
        <p className="text-gray-600">
          Configure your family for intelligent pickup coordination
        </p>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">
            Step {currentStep} of {totalSteps}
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
      <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
        {renderStepContent()}
      </div>

      {/* Navigation Buttons */}
      <div className="flex justify-between">
        <button
          type="button"
          onClick={prevStep}
          disabled={currentStep === 1}
          className={`px-6 py-3 rounded-lg font-medium transition-colors ${
            currentStep === 1
              ? "bg-gray-300 text-gray-500 cursor-not-allowed"
              : "bg-gray-600 text-white hover:bg-gray-700"
          }`}
        >
          ← Previous
        </button>

        <div className="flex space-x-4">
          {currentStep < totalSteps ? (
            <button
              type="button"
              onClick={nextStep}
              className="px-6 py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition-colors"
            >
              Next →
            </button>
          ) : (
            <button
              type="button"
              onClick={saveConfiguration}
              className="px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
            >
              ✅ Save Configuration
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
