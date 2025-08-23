import React, { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { ChecklistIcon, CloseIcon } from '@/components/Icons';
import { generateChecklist } from '@/services/api';
import type { ChecklistRequest, ChecklistItem } from '@/types';

interface ChecklistPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

export const ChecklistPanel: React.FC<ChecklistPanelProps> = ({ isOpen, onClose }) => {
  const [request, setRequest] = useState<ChecklistRequest>({
    title: '',
    description: '',
    min_items: 3,
    max_items: 7,
  });

  const checklistMutation = useMutation({
    mutationFn: generateChecklist,
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!request.title.trim()) return;
    
    checklistMutation.mutate(request);
  };

  const handleReset = () => {
    setRequest({
      title: '',
      description: '',
      min_items: 3,
      max_items: 7,
    });
    checklistMutation.reset();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-30 z-50 flex items-center justify-center p-4 backdrop-blur-sm">
      <div className="bg-white rounded-2xl shadow-2xl shadow-slate-900/20 w-full max-w-2xl max-h-[90vh] overflow-hidden animate-fade-in-scale-up">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-200">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center">
              <ChecklistIcon className="w-6 h-6 text-white"/>
            </div>
            <div>
              <h2 className="text-xl font-bold text-slate-800">Generate Meeting Checklist</h2>
              <p className="text-slate-500 text-sm">AI-powered checklist generation</p>
            </div>
          </div>
          <button 
            onClick={onClose} 
            className="text-slate-400 hover:text-slate-800 transition-colors p-1"
          >
            <CloseIcon className="w-6 h-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-140px)]">
          {!checklistMutation.data && !checklistMutation.error && (
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label htmlFor="title" className="block text-sm font-medium text-slate-700 mb-1">
                  Meeting Title *
                </label>
                <input
                  type="text"
                  id="title"
                  value={request.title}
                  onChange={(e) => setRequest(prev => ({ ...prev, title: e.target.value }))}
                  placeholder="e.g., Weekly Team Standup"
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  required
                />
              </div>

              <div>
                <label htmlFor="description" className="block text-sm font-medium text-slate-700 mb-1">
                  Meeting Description (optional)
                </label>
                <textarea
                  id="description"
                  value={request.description}
                  onChange={(e) => setRequest(prev => ({ ...prev, description: e.target.value }))}
                  placeholder="Provide additional context about the meeting..."
                  rows={3}
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent resize-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label htmlFor="min_items" className="block text-sm font-medium text-slate-700 mb-1">
                    Min Items
                  </label>
                  <input
                    type="number"
                    id="min_items"
                    min="1"
                    max="15"
                    value={request.min_items}
                    onChange={(e) => setRequest(prev => ({ ...prev, min_items: parseInt(e.target.value) || 3 }))}
                    className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  />
                </div>
                <div>
                  <label htmlFor="max_items" className="block text-sm font-medium text-slate-700 mb-1">
                    Max Items
                  </label>
                  <input
                    type="number"
                    id="max_items"
                    min="1"
                    max="15"
                    value={request.max_items}
                    onChange={(e) => setRequest(prev => ({ ...prev, max_items: parseInt(e.target.value) || 7 }))}
                    className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  />
                </div>
              </div>

              <div className="flex justify-between pt-4">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 text-slate-600 hover:text-slate-800 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={checklistMutation.isPending || !request.title.trim()}
                  className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-500 disabled:bg-slate-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
                >
                  {checklistMutation.isPending && (
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  )}
                  Generate Checklist
                </button>
              </div>
            </form>
          )}

          {checklistMutation.isPending && (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-green-600 mx-auto mb-4"></div>
              <p className="text-slate-600">Generating your meeting checklist...</p>
            </div>
          )}

          {checklistMutation.error && (
            <div className="text-center py-8">
              <div className="bg-red-50 border border-red-200 text-red-800 p-4 rounded-lg mb-4">
                <p className="font-semibold">Error Generating Checklist</p>
                <p className="text-sm mt-1">{checklistMutation.error.message}</p>
              </div>
              <button
                onClick={handleReset}
                className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-500 transition-colors"
              >
                Try Again
              </button>
            </div>
          )}

          {checklistMutation.data && checklistMutation.data.status === 'success' && (
            <div>
              <div className="bg-green-50 border border-green-200 p-4 rounded-lg mb-6">
                <div className="flex items-center gap-2 mb-2">
                  <ChecklistIcon className="w-5 h-5 text-green-600" />
                  <span className="font-semibold text-green-800">Checklist Generated Successfully!</span>
                </div>
                <p className="text-green-700 text-sm">{checklistMutation.data.message}</p>
              </div>

              <div className="space-y-3">
                <h3 className="text-lg font-semibold text-slate-800 mb-4">Meeting Checklist for "{request.title}"</h3>
                {checklistMutation.data.checklist?.map((item: ChecklistItem, index: number) => (
                  <div key={index} className="border border-slate-200 rounded-lg p-4 hover:bg-slate-50 transition-colors">
                    <div className="flex items-start gap-3">
                      <div className="w-6 h-6 border-2 border-slate-300 rounded flex-shrink-0 mt-0.5"></div>
                      <div>
                        <h4 className="font-medium text-slate-800">{item.item}</h4>
                        <p className="text-sm text-slate-600 mt-1">{item.description}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex justify-between pt-6">
                <button
                  onClick={handleReset}
                  className="px-4 py-2 text-slate-600 hover:text-slate-800 transition-colors"
                >
                  Generate Another
                </button>
                <button
                  onClick={onClose}
                  className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-500 transition-colors"
                >
                  Done
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};