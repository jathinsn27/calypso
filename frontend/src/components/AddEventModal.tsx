import React, { useState } from 'react';
import type { CalendarEvent, FamilyMember } from '@/types';
import { FAMILY_MEMBERS } from '@/constants';
import { CloseIcon } from '@/components/Icons';

interface AddEventModalProps {
  isOpen: boolean;
  onClose: () => void;
  onAddEvent: (event: CalendarEvent) => void;
  initialDate?: Date;
}

export const AddEventModal: React.FC<AddEventModalProps> = ({ 
  isOpen, 
  onClose, 
  onAddEvent,
  initialDate = new Date()
}) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    location: '',
    start: new Date(initialDate.getFullYear(), initialDate.getMonth(), initialDate.getDate(), 9, 0).toISOString().slice(0, 16),
    end: new Date(initialDate.getFullYear(), initialDate.getMonth(), initialDate.getDate(), 10, 0).toISOString().slice(0, 16),
    ownerId: FAMILY_MEMBERS[0].id
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.title.trim()) return;

    const selectedOwner = FAMILY_MEMBERS.find(fm => fm.id === formData.ownerId)!;
    
    const newEvent: CalendarEvent = {
      id: `evt-${Date.now()}-${Math.random()}`,
      title: formData.title,
      description: formData.description || undefined,
      location: formData.location || undefined,
      start: new Date(formData.start),
      end: new Date(formData.end),
      ownerId: formData.ownerId,
      participants: [selectedOwner]
    };

    onAddEvent(newEvent);
    handleClose();
  };

  const handleClose = () => {
    setFormData({
      title: '',
      description: '',
      location: '',
      start: new Date(initialDate.getFullYear(), initialDate.getMonth(), initialDate.getDate(), 9, 0).toISOString().slice(0, 16),
      end: new Date(initialDate.getFullYear(), initialDate.getMonth(), initialDate.getDate(), 10, 0).toISOString().slice(0, 16),
      ownerId: FAMILY_MEMBERS[0].id
    });
    onClose();
  };

  if (!isOpen) return null;

  const selectedOwner = FAMILY_MEMBERS.find(fm => fm.id === formData.ownerId)!;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" onClick={handleClose}>
      <div 
        className="bg-white rounded-2xl shadow-xl w-96 max-w-[90vw] max-h-[90vh] overflow-y-auto"
        onClick={e => e.stopPropagation()}
      >
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-bold text-slate-800">Add New Event</h2>
            <button onClick={handleClose} className="text-slate-400 hover:text-slate-800 transition-colors">
              <CloseIcon className="w-5 h-5" />
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Event Title *</label>
              <input
                type="text"
                value={formData.title}
                onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                placeholder="Enter event title"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Assigned To</label>
              <div className="flex items-center space-x-2">
                <img src={selectedOwner.avatarUrl} alt={selectedOwner.name} className="w-6 h-6 rounded-full" />
                <select
                  value={formData.ownerId}
                  onChange={(e) => setFormData(prev => ({ ...prev, ownerId: e.target.value }))}
                  className="flex-1 px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                >
                  {FAMILY_MEMBERS.map(member => (
                    <option key={member.id} value={member.id}>{member.name}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Start Time</label>
                <input
                  type="datetime-local"
                  value={formData.start}
                  onChange={(e) => setFormData(prev => ({ ...prev, start: e.target.value }))}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">End Time</label>
                <input
                  type="datetime-local"
                  value={formData.end}
                  onChange={(e) => setFormData(prev => ({ ...prev, end: e.target.value }))}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
              <textarea
                value={formData.description}
                onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none h-20"
                placeholder="Event description (optional)"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Location</label>
              <input
                type="text"
                value={formData.location}
                onChange={(e) => setFormData(prev => ({ ...prev, location: e.target.value }))}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                placeholder="Event location (optional)"
              />
            </div>

            <div className="flex space-x-3 pt-4 border-t border-slate-200">
              <button
                type="submit"
                className="flex-1 bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors font-medium"
              >
                Create Event
              </button>
              <button
                type="button"
                onClick={handleClose}
                className="px-4 py-2 bg-slate-200 text-slate-700 rounded-lg hover:bg-slate-300 transition-colors"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};