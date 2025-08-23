import React, { useState, useEffect } from 'react';
import { UsersIcon, MapPinIcon, ClockIcon, HomeIcon, CarIcon } from './Icons';

interface Parent {
  name: string;
  work_schedule: string;
  pickup_preference: string;
  work_location: string;
  availability_score?: number;
}

interface Child {
  name: string;
  age: number;
  school?: string;
  grade?: string;
}

interface FamilyData {
  family_name: string;
  parents: Parent[];
  children: Child[];
}

interface FamilySetupWizardProps {
  onComplete: (familyData: FamilyData) => void;
  onClose: () => void;
}

const FamilySetupWizard: React.FC<FamilySetupWizardProps> = ({ onComplete, onClose }) => {
  const [step, setStep] = useState(1);
  const [familyData, setFamilyData] = useState<FamilyData>({
    family_name: '',
    parents: [],
    children: []
  });
  const [currentParent, setCurrentParent] = useState<Parent>({
    name: '',
    work_schedule: '',
    pickup_preference: '',
    work_location: ''
  });
  const [currentChild, setCurrentChild] = useState<Child>({
    name: '',
    age: 0,
    school: '',
    grade: ''
  });

  const workScheduleOptions = [
    { value: '9-5_weekdays', label: 'Standard 9-5 weekdays' },
    { value: 'flexible', label: 'Flexible hours' },
    { value: 'work_from_home', label: 'Work from home' },
    { value: 'shift_work', label: 'Shift work' },
    { value: 'custom', label: 'Custom schedule' }
  ];

  const pickupPreferenceOptions = [
    { value: 'after_work', label: 'After work only' },
    { value: 'anytime', label: 'Anytime (flexible)' },
    { value: 'limited', label: 'Limited availability' },
    { value: 'emergency_only', label: 'Emergency only' }
  ];

  const handleFamilyNameSubmit = () => {
    if (familyData.family_name.trim()) {
      setStep(2);
    }
  };

  const handleParentSubmit = () => {
    if (currentParent.name && currentParent.work_schedule && currentParent.pickup_preference && currentParent.work_location) {
      const parentWithScore = {
        ...currentParent,
        availability_score: currentParent.pickup_preference === 'anytime' ? 8 : 5
      };
      
      setFamilyData(prev => ({
        ...prev,
        parents: [...prev.parents, parentWithScore]
      }));
      
      setCurrentParent({
        name: '',
        work_schedule: '',
        pickup_preference: '',
        work_location: ''
      });
      
      if (familyData.parents.length === 0) {
        // First parent added, ask for second
        setStep(3);
      } else {
        // Second parent added, move to children
        setStep(4);
      }
    }
  };

  const handleChildSubmit = () => {
    if (currentChild.name && currentChild.age > 0) {
      setFamilyData(prev => ({
        ...prev,
        children: [...prev.children, currentChild]
      }));
      
      setCurrentChild({
        name: '',
        age: 0,
        school: '',
        grade: ''
      });
    }
  };

  const handleFinishSetup = () => {
    if (familyData.children.length > 0) {
      onComplete(familyData);
    }
  };

  const renderStep1 = () => (
    <div className="space-y-6">
      <div className="text-center">
        <HomeIcon className="w-16 h-16 text-blue-500 mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Welcome to FamilyFlow!</h2>
        <p className="text-gray-600">Let's set up your family for intelligent coordination</p>
      </div>
      
      <div className="space-y-4">
        <label className="block">
          <span className="text-sm font-medium text-gray-700">Family Name</span>
          <input
            type="text"
            value={familyData.family_name}
            onChange={(e) => setFamilyData(prev => ({ ...prev, family_name: e.target.value }))}
            placeholder="e.g., The Smith Family"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>
        
        <button
          onClick={handleFamilyNameSubmit}
          disabled={!familyData.family_name.trim()}
          className="w-full py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Continue
        </button>
      </div>
    </div>
  );

  const renderParentStep = (parentNum: number) => (
    <div className="space-y-6">
      <div className="text-center">
        <UsersIcon className="w-16 h-16 text-green-500 mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Parent {parentNum} Setup</h2>
        <p className="text-gray-600">Tell us about the {parentNum === 1 ? 'first' : 'second'} parent</p>
      </div>
      
      <div className="space-y-4">
        <label className="block">
          <span className="text-sm font-medium text-gray-700">Name</span>
          <input
            type="text"
            value={currentParent.name}
            onChange={(e) => setCurrentParent(prev => ({ ...prev, name: e.target.value }))}
            placeholder={parentNum === 1 ? "e.g., Sarah" : "e.g., John"}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-gray-700 flex items-center">
            <ClockIcon className="w-4 h-4 mr-2" />
            Work Schedule
          </span>
          <select
            value={currentParent.work_schedule}
            onChange={(e) => setCurrentParent(prev => ({ ...prev, work_schedule: e.target.value }))}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">Select work schedule</option>
            {workScheduleOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="text-sm font-medium text-gray-700 flex items-center">
            <CarIcon className="w-4 h-4 mr-2" />
            Pickup Preference
          </span>
          <select
            value={currentParent.pickup_preference}
            onChange={(e) => setCurrentParent(prev => ({ ...prev, pickup_preference: e.target.value }))}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">Select pickup preference</option>
            {pickupPreferenceOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="text-sm font-medium text-gray-700 flex items-center">
            <MapPinIcon className="w-4 h-4 mr-2" />
            Work Location
          </span>
          <input
            type="text"
            value={currentParent.work_location}
            onChange={(e) => setCurrentParent(prev => ({ ...prev, work_location: e.target.value }))}
            placeholder="e.g., Downtown Office, Home Office"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>

        <div className="flex space-x-3">
          <button
            onClick={() => setStep(step - 1)}
            className="flex-1 py-2 px-4 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            Back
          </button>
          <button
            onClick={handleParentSubmit}
            disabled={!currentParent.name || !currentParent.work_schedule || !currentParent.pickup_preference || !currentParent.work_location}
            className="flex-1 py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {parentNum === 1 ? 'Add Parent 2' : 'Continue to Children'}
          </button>
        </div>
      </div>
    </div>
  );

  const renderChildStep = () => (
    <div className="space-y-6">
      <div className="text-center">
        <UsersIcon className="w-16 h-16 text-purple-500 mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Children Setup</h2>
        <p className="text-gray-600">Add your children to the family</p>
      </div>
      
      <div className="space-y-4">
        <label className="block">
          <span className="text-sm font-medium text-gray-700">Child Name</span>
          <input
            type="text"
            value={currentChild.name}
            onChange={(e) => setCurrentChild(prev => ({ ...prev, name: e.target.value }))}
            placeholder="e.g., Emma"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-gray-700">Age</span>
          <input
            type="number"
            value={currentChild.age || ''}
            onChange={(e) => setCurrentChild(prev => ({ ...prev, age: parseInt(e.target.value) || 0 }))}
            placeholder="e.g., 8"
            min="1"
            max="18"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-gray-700">School (Optional)</span>
          <input
            type="text"
            value={currentChild.school}
            onChange={(e) => setCurrentChild(prev => ({ ...prev, school: e.target.value }))}
            placeholder="e.g., Lincoln Elementary"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-gray-700">Grade (Optional)</span>
          <input
            type="text"
            value={currentChild.grade}
            onChange={(e) => setCurrentChild(prev => ({ ...prev, grade: e.target.value }))}
            placeholder="e.g., 3rd Grade"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </label>

        <button
          onClick={handleChildSubmit}
          disabled={!currentChild.name || currentChild.age === 0}
          className="w-full py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Add Child
        </button>

        {familyData.children.length > 0 && (
          <div className="border-t pt-4">
            <h3 className="font-medium text-gray-900 mb-2">Added Children:</h3>
            <ul className="space-y-1">
              {familyData.children.map((child, index) => (
                <li key={index} className="text-sm text-gray-600">
                  {child.name}, {child.age} years old
                  {child.school && ` - ${child.school}`}
                  {child.grade && ` (${child.grade})`}
                </li>
              ))}
            </ul>
          </div>
        )}

        <div className="flex space-x-3">
          <button
            onClick={() => setStep(3)}
            className="flex-1 py-2 px-4 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            Back
          </button>
          {familyData.children.length > 0 && (
            <button
              onClick={handleFinishSetup}
              className="flex-1 py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Complete Setup
            </button>
          )}
        </div>
      </div>
    </div>
  );

  const renderSummary = () => (
    <div className="space-y-6">
      <div className="text-center">
        <HomeIcon className="w-16 h-16 text-blue-500 mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Setup Complete!</h2>
        <p className="text-gray-600">Your family profile has been created</p>
      </div>

      <div className="bg-gray-50 p-4 rounded-lg">
        <h3 className="font-bold text-lg mb-3">{familyData.family_name}</h3>
        
        <div className="mb-4">
          <h4 className="font-medium text-gray-900 mb-2">Parents:</h4>
          {familyData.parents.map((parent, index) => (
            <div key={index} className="text-sm text-gray-600 mb-1">
              <strong>{parent.name}</strong> - {parent.work_schedule} work, {parent.pickup_preference} pickup availability
            </div>
          ))}
        </div>

        <div>
          <h4 className="font-medium text-gray-900 mb-2">Children:</h4>
          {familyData.children.map((child, index) => (
            <div key={index} className="text-sm text-gray-600 mb-1">
              <strong>{child.name}</strong>, {child.age} years old
              {child.school && ` - ${child.school}`}
            </div>
          ))}
        </div>
      </div>

      <button
        onClick={handleFinishSetup}
        className="w-full py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
      >
        Start Using FamilyFlow
      </button>
    </div>
  );

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-full max-w-md bg-white rounded-lg shadow-lg">
        <div className="flex justify-between items-center mb-4">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white text-sm font-bold">
              {step}
            </div>
            <span className="text-sm text-gray-500">Step {step} of 4</span>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            ✕
          </button>
        </div>

        {step === 1 && renderStep1()}
        {step === 2 && renderParentStep(1)}
        {step === 3 && renderParentStep(2)}
        {step === 4 && renderChildStep()}
      </div>
    </div>
  );
};

export default FamilySetupWizard;