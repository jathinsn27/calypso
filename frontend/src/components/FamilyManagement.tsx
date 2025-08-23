import React, { useState, useEffect } from 'react';
import { UsersIcon, PlusIcon, SettingsIcon, CalendarIcon, UserCheckIcon, BellIcon, MapPinIcon, ClockIcon } from './Icons';

interface Family {
  family_id: string;
  family_name: string;
  parents: Array<{
    name: string;
    work_schedule: string;
    pickup_preference: string;
    work_location: string;
    availability_score?: number;
  }>;
  children: Array<{
    name: string;
    age: number;
    school?: string;
    grade?: string;
  }>;
}

interface FamilyManagementProps {
  currentFamily?: Family;
  onFamilyChange?: (family: Family) => void;
  onShowSetupWizard?: () => void;
}

const FamilyManagement: React.FC<FamilyManagementProps> = ({
  currentFamily,
  onFamilyChange,
  onShowSetupWizard
}) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [coordinationRequests, setCoordinationRequests] = useState([]);

  // Load coordination requests for the family
  useEffect(() => {
    if (currentFamily?.family_id) {
      loadCoordinationRequests();
    }
  }, [currentFamily]);

  const loadCoordinationRequests = async () => {
    try {
      // This would fetch actual coordination requests from the API
      // For now, showing mock data
      setCoordinationRequests([
        {
          id: 'req-1',
          child_name: 'Max',
          activity: 'Soccer Practice',
          pickup_time: '17:30',
          status: 'pending',
          assigned_parent: null
        },
        {
          id: 'req-2',
          child_name: 'Emma',
          activity: 'Piano Lesson',
          pickup_time: '16:00',
          status: 'assigned',
          assigned_parent: 'Sarah'
        }
      ]);
    } catch (error) {
      console.error('Failed to load coordination requests:', error);
    }
  };

  const getWorkScheduleDisplay = (schedule: string) => {
    const scheduleMap: { [key: string]: string } = {
      '9-5_weekdays': '9-5 Weekdays',
      'flexible': 'Flexible Hours',
      'work_from_home': 'Work from Home',
      'shift_work': 'Shift Work',
      'custom': 'Custom Schedule'
    };
    return scheduleMap[schedule] || schedule;
  };

  const getPickupPreferenceDisplay = (preference: string) => {
    const prefMap: { [key: string]: string } = {
      'after_work': 'After work only',
      'anytime': 'Anytime',
      'limited': 'Limited availability',
      'emergency_only': 'Emergency only'
    };
    return prefMap[preference] || preference;
  };

  const getAvailabilityColor = (score?: number) => {
    if (!score) return 'text-gray-500';
    if (score >= 8) return 'text-green-600';
    if (score >= 5) return 'text-yellow-600';
    return 'text-red-600';
  };

  if (!currentFamily) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="text-center">
          <UsersIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No Family Profile</h3>
          <p className="text-gray-500 mb-4">
            Set up your family profile to enable coordination features
          </p>
          <button
            onClick={onShowSetupWizard}
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            <PlusIcon className="w-4 h-4 mr-2" />
            Set Up Family
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Family Header */}
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="flex-shrink-0">
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                <UsersIcon className="w-5 h-5 text-blue-600" />
              </div>
            </div>
            <div>
              <h3 className="text-lg font-medium text-gray-900">{currentFamily.family_name}</h3>
              <p className="text-sm text-gray-500">
                {currentFamily.parents.length} parent{currentFamily.parents.length !== 1 ? 's' : ''}, {' '}
                {currentFamily.children.length} child{currentFamily.children.length !== 1 ? 'ren' : ''}
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            {coordinationRequests.some((req: any) => req.status === 'pending') && (
              <div className="flex items-center text-orange-600">
                <BellIcon className="w-4 h-4 mr-1" />
                <span className="text-sm font-medium">
                  {coordinationRequests.filter((req: any) => req.status === 'pending').length}
                </span>
              </div>
            )}
            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="p-2 text-gray-400 hover:text-gray-600 rounded-full hover:bg-gray-100"
            >
              <SettingsIcon className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Expanded Family Details */}
      {isExpanded && (
        <div className="px-6 py-4 space-y-6">
          {/* Parents Section */}
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-3 flex items-center">
              <UserCheckIcon className="w-4 h-4 mr-2" />
              Parents
            </h4>
            <div className="space-y-3">
              {currentFamily.parents.map((parent, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium text-gray-900">{parent.name}</span>
                      <span className={`text-sm font-medium ${getAvailabilityColor(parent.availability_score)}`}>
                        Score: {parent.availability_score || 'N/A'}
                      </span>
                    </div>
                    <div className="space-y-1 text-xs text-gray-600">
                      <div className="flex items-center">
                        <ClockIcon className="w-3 h-3 mr-1" />
                        {getWorkScheduleDisplay(parent.work_schedule)}
                      </div>
                      <div className="flex items-center">
                        <MapPinIcon className="w-3 h-3 mr-1" />
                        {parent.work_location}
                      </div>
                      <div className="flex items-center">
                        <CalendarIcon className="w-3 h-3 mr-1" />
                        {getPickupPreferenceDisplay(parent.pickup_preference)}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Children Section */}
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-3 flex items-center">
              <UsersIcon className="w-4 h-4 mr-2" />
              Children
            </h4>
            <div className="space-y-3">
              {currentFamily.children.map((child, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <div className="font-medium text-gray-900">{child.name}</div>
                    <div className="text-sm text-gray-600">
                      {child.age} years old
                      {child.school && ` • ${child.school}`}
                      {child.grade && ` • ${child.grade}`}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Recent Coordination Requests */}
          {coordinationRequests.length > 0 && (
            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3 flex items-center">
                <BellIcon className="w-4 h-4 mr-2" />
                Coordination Requests
              </h4>
              <div className="space-y-3">
                {coordinationRequests.slice(0, 3).map((request: any) => (
                  <div key={request.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium text-gray-900">{request.child_name}</span>
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          request.status === 'pending' 
                            ? 'bg-orange-100 text-orange-800'
                            : 'bg-green-100 text-green-800'
                        }`}>
                          {request.status}
                        </span>
                      </div>
                      <div className="text-sm text-gray-600">
                        {request.activity} • {request.pickup_time}
                        {request.assigned_parent && ` • Assigned to ${request.assigned_parent}`}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex space-x-3">
            <button className="flex-1 px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500">
              Edit Family
            </button>
            <button className="flex-1 px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500">
              View Calendar
            </button>
          </div>
        </div>
      )}

      {/* Quick Actions (Always Visible) */}
      {!isExpanded && coordinationRequests.length > 0 && (
        <div className="px-6 py-3 bg-gray-50 border-t border-gray-200">
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center text-gray-600">
              <BellIcon className="w-4 h-4 mr-1" />
              <span>
                {coordinationRequests.filter((req: any) => req.status === 'pending').length} pending requests
              </span>
            </div>
            <button 
              onClick={() => setIsExpanded(true)}
              className="text-blue-600 hover:text-blue-700 font-medium"
            >
              View Details
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default FamilyManagement;