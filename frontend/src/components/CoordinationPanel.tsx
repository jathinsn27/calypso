import React, { useState, useEffect } from 'react';
import { CarIcon, ClockIcon, MapPinIcon, UserIcon, CheckCircleIcon, AlertCircleIcon, CalendarIcon, BotIcon } from './Icons';

interface CoordinationRequest {
  id: string;
  child_name: string;
  activity_name: string;
  pickup_time: string;
  pickup_day: string;
  location: string;
  status: 'pending' | 'assigned' | 'completed' | 'cancelled';
  assigned_parent?: string;
  priority: 'low' | 'medium' | 'high' | 'urgent';
  created_at: string;
  confidence_score?: number;
  ai_reasoning?: string;
}

interface CoordinationPanelProps {
  familyId: string;
  onRequestUpdate?: (request: CoordinationRequest) => void;
}

const CoordinationPanel: React.FC<CoordinationPanelProps> = ({ familyId, onRequestUpdate }) => {
  const [requests, setRequests] = useState<CoordinationRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newRequest, setNewRequest] = useState({
    child_name: '',
    activity_name: '',
    pickup_time: '',
    pickup_day: '',
    location: '',
    priority: 'medium' as const
  });

  useEffect(() => {
    loadCoordinationRequests();
  }, [familyId]);

  const loadCoordinationRequests = async () => {
    setLoading(true);
    try {
      // Mock data for demonstration - would be API call in real implementation
      const mockRequests: CoordinationRequest[] = [
        {
          id: 'req-1',
          child_name: 'Max',
          activity_name: 'Soccer Practice',
          pickup_time: '17:30',
          pickup_day: 'Tuesday',
          location: 'Community Center',
          status: 'pending',
          priority: 'high',
          created_at: '2025-08-23T10:00:00Z',
          confidence_score: 0.85,
          ai_reasoning: 'Sarah has optimal availability and location proximity for this pickup.'
        },
        {
          id: 'req-2',
          child_name: 'Emma',
          activity_name: 'Piano Lesson',
          pickup_time: '16:00',
          pickup_day: 'Thursday',
          location: 'Music Academy',
          status: 'assigned',
          assigned_parent: 'Sarah',
          priority: 'medium',
          created_at: '2025-08-22T14:30:00Z',
          confidence_score: 0.92
        },
        {
          id: 'req-3',
          child_name: 'Max',
          activity_name: 'Basketball Game',
          pickup_time: '19:00',
          pickup_day: 'Friday',
          location: 'School Gym',
          status: 'completed',
          assigned_parent: 'John',
          priority: 'medium',
          created_at: '2025-08-21T09:15:00Z'
        }
      ];
      setRequests(mockRequests);
    } catch (error) {
      console.error('Failed to load coordination requests:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateRequest = async () => {
    try {
      const request: CoordinationRequest = {
        id: `req-${Date.now()}`,
        ...newRequest,
        status: 'pending',
        created_at: new Date().toISOString()
      };

      // This would be an API call in real implementation
      setRequests(prev => [request, ...prev]);
      setNewRequest({
        child_name: '',
        activity_name: '',
        pickup_time: '',
        pickup_day: '',
        location: '',
        priority: 'medium'
      });
      setShowCreateForm(false);
      
      if (onRequestUpdate) {
        onRequestUpdate(request);
      }
    } catch (error) {
      console.error('Failed to create coordination request:', error);
    }
  };

  const handleAIAssignment = async (requestId: string) => {
    try {
      // This would call the AI assignment API
      const response = await fetch('/api/ai/coordination/suggest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          request_id: requestId,
          family_id: familyId
        })
      });

      if (response.ok) {
        const suggestion = await response.json();
        setRequests(prev => 
          prev.map(req => 
            req.id === requestId 
              ? { 
                  ...req, 
                  status: 'assigned', 
                  assigned_parent: suggestion.assigned_parent,
                  confidence_score: suggestion.confidence_score,
                  ai_reasoning: suggestion.reasoning
                }
              : req
          )
        );
      }
    } catch (error) {
      console.error('Failed to get AI assignment:', error);
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'urgent': return 'text-red-600 bg-red-100';
      case 'high': return 'text-orange-600 bg-orange-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'low': return 'text-green-600 bg-green-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending': return 'text-orange-600 bg-orange-100';
      case 'assigned': return 'text-blue-600 bg-blue-100';
      case 'completed': return 'text-green-600 bg-green-100';
      case 'cancelled': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="space-y-3">
            <div className="h-16 bg-gray-200 rounded"></div>
            <div className="h-16 bg-gray-200 rounded"></div>
            <div className="h-16 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <CarIcon className="w-6 h-6 text-blue-600" />
            <h3 className="text-lg font-medium text-gray-900">Coordination Center</h3>
          </div>
          <button
            onClick={() => setShowCreateForm(!showCreateForm)}
            className="inline-flex items-center px-3 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            <CalendarIcon className="w-4 h-4 mr-2" />
            New Request
          </button>
        </div>
      </div>

      {/* Create Form */}
      {showCreateForm && (
        <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
          <h4 className="text-sm font-medium text-gray-900 mb-3">Create Coordination Request</h4>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-gray-700">Child Name</label>
              <input
                type="text"
                value={newRequest.child_name}
                onChange={(e) => setNewRequest(prev => ({ ...prev, child_name: e.target.value }))}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                placeholder="e.g., Max"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-700">Activity</label>
              <input
                type="text"
                value={newRequest.activity_name}
                onChange={(e) => setNewRequest(prev => ({ ...prev, activity_name: e.target.value }))}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                placeholder="e.g., Soccer Practice"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-700">Pickup Time</label>
              <input
                type="time"
                value={newRequest.pickup_time}
                onChange={(e) => setNewRequest(prev => ({ ...prev, pickup_time: e.target.value }))}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-700">Day</label>
              <select
                value={newRequest.pickup_day}
                onChange={(e) => setNewRequest(prev => ({ ...prev, pickup_day: e.target.value }))}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">Select day</option>
                <option value="Monday">Monday</option>
                <option value="Tuesday">Tuesday</option>
                <option value="Wednesday">Wednesday</option>
                <option value="Thursday">Thursday</option>
                <option value="Friday">Friday</option>
                <option value="Saturday">Saturday</option>
                <option value="Sunday">Sunday</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-700">Location</label>
              <input
                type="text"
                value={newRequest.location}
                onChange={(e) => setNewRequest(prev => ({ ...prev, location: e.target.value }))}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                placeholder="e.g., Community Center"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-700">Priority</label>
              <select
                value={newRequest.priority}
                onChange={(e) => setNewRequest(prev => ({ ...prev, priority: e.target.value as any }))}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
          </div>
          <div className="flex justify-end space-x-3 mt-4">
            <button
              onClick={() => setShowCreateForm(false)}
              className="px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              onClick={handleCreateRequest}
              disabled={!newRequest.child_name || !newRequest.activity_name || !newRequest.pickup_time}
              className="px-3 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Create Request
            </button>
          </div>
        </div>
      )}

      {/* Requests List */}
      <div className="divide-y divide-gray-200">
        {requests.length === 0 ? (
          <div className="px-6 py-8 text-center">
            <CarIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No Coordination Requests</h3>
            <p className="text-gray-500 mb-4">Create your first coordination request to get started</p>
            <button
              onClick={() => setShowCreateForm(true)}
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700"
            >
              Create Request
            </button>
          </div>
        ) : (
          requests.map((request) => (
            <div key={request.id} className="px-6 py-4">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <h4 className="text-sm font-medium text-gray-900">
                      {request.child_name} - {request.activity_name}
                    </h4>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getPriorityColor(request.priority)}`}>
                      {request.priority}
                    </span>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(request.status)}`}>
                      {request.status}
                    </span>
                  </div>
                  
                  <div className="flex items-center space-x-4 text-sm text-gray-600 mb-2">
                    <div className="flex items-center">
                      <ClockIcon className="w-4 h-4 mr-1" />
                      {request.pickup_day} at {request.pickup_time}
                    </div>
                    <div className="flex items-center">
                      <MapPinIcon className="w-4 h-4 mr-1" />
                      {request.location}
                    </div>
                    {request.assigned_parent && (
                      <div className="flex items-center">
                        <UserIcon className="w-4 h-4 mr-1" />
                        {request.assigned_parent}
                      </div>
                    )}
                  </div>

                  {request.confidence_score && (
                    <div className="flex items-center text-xs text-gray-500 mb-2">
                      <BotIcon className="w-3 h-3 mr-1" />
                      AI Confidence: {Math.round(request.confidence_score * 100)}%
                    </div>
                  )}

                  {request.ai_reasoning && (
                    <div className="bg-blue-50 border border-blue-200 rounded p-2 text-xs text-blue-800">
                      <strong>AI Reasoning:</strong> {request.ai_reasoning}
                    </div>
                  )}
                </div>

                <div className="flex items-center space-x-2 ml-4">
                  {request.status === 'pending' && (
                    <button
                      onClick={() => handleAIAssignment(request.id)}
                      className="inline-flex items-center px-2 py-1 border border-transparent text-xs font-medium rounded text-blue-700 bg-blue-100 hover:bg-blue-200"
                    >
                      <BotIcon className="w-3 h-3 mr-1" />
                      AI Assign
                    </button>
                  )}
                  {request.status === 'assigned' && (
                    <CheckCircleIcon className="w-5 h-5 text-green-600" />
                  )}
                  {request.status === 'pending' && (
                    <AlertCircleIcon className="w-5 h-5 text-orange-600" />
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default CoordinationPanel;