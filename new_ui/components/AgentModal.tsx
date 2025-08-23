
import React, { useState } from 'react';
import type { AgentResponse } from '../types';

interface AgentModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (prompt: string) => void;
  isLoading: boolean;
  result: AgentResponse | null;
  error: string | null;
}

const CloseIcon: React.FC<{ className?: string }> = ({ className }) => (
  <svg className={className} width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M18 6L6 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    <path d="M6 6L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

const SparklesIcon: React.FC<{ className?: string }> = ({ className }) => (
    <svg className={className} width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 2L14.09 8.26L20 10.35L14.09 12.44L12 18.7L9.91 12.44L4 10.35L9.91 8.26L12 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M18.36 18.36L18.86 19.36L19.36 18.36L20.36 17.86L19.36 17.36L18.86 16.36L18.36 17.36L17.36 17.86L18.36 18.36Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M6.64001 6.64001L7.14001 7.64001L7.64001 6.64001L8.64001 6.14001L7.64001 5.64001L7.14001 4.64001L6.64001 5.64001L5.64001 6.14001L6.64001 6.64001Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);


export const AgentModal: React.FC<AgentModalProps> = ({ isOpen, onClose, onSubmit, isLoading, result, error }) => {
  const [prompt, setPrompt] = useState('');

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (prompt.trim()) {
      onSubmit(prompt);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-30 z-50 flex items-center justify-center p-4 backdrop-blur-md">
      <div className="bg-slate-50 border border-slate-200/50 rounded-2xl shadow-2xl shadow-slate-900/20 w-full max-w-2xl transform transition-all duration-300 scale-100 p-8 relative animate-fade-in-scale-up">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-slate-800 transition-colors">
          <CloseIcon className="w-6 h-6" />
        </button>
        
        <div className="flex items-center space-x-4 mb-6">
            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-violet-500 to-violet-600 flex items-center justify-center shadow-lg shadow-violet-500/30">
                <SparklesIcon className="w-7 h-7 text-white"/>
            </div>
            <div>
              <h2 className="text-2xl font-bold text-slate-800">Ask LifeOps AI</h2>
              <p className="text-slate-500">Let me handle the coordination for you.</p>
            </div>
        </div>

        <p className="text-slate-500 mb-6 text-sm">Try "Who can pick up Max tomorrow at 3pm?" or "Find a sushi place for 2 tonight".</p>

        <form onSubmit={handleSubmit}>
          <input
            type="text"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Type your request here..."
            className="w-full bg-slate-100 border border-slate-300 rounded-lg p-4 text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-violet-500"
            disabled={isLoading}
          />
        </form>
        
        <div className="mt-6 min-h-[100px] flex items-center justify-center">
            {isLoading && (
                 <div className="flex items-center justify-center space-x-3 text-slate-500">
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-violet-500"></div>
                    <span>LifeOps is thinking...</span>
                </div>
            )}
            {error && (
                <div className="bg-red-50 border border-red-200 text-red-800 p-4 rounded-lg w-full">
                    <p className="font-semibold">Request Failed</p>
                    <p className="text-sm">{error}</p>
                </div>
            )}
            {result && (
                <div className="bg-violet-50 p-4 rounded-lg border border-violet-200 w-full animate-fade-in-scale-up">
                   <p className="text-violet-700 font-semibold mb-2">{result.assignedPerson ? `Task Assigned to ${result.assignedPerson}!` : `Scheduling Conflict`}</p>
                   <p className="text-sm text-slate-600">{result.reasoning}</p>
                </div>
            )}
        </div>
      </div>
    </div>
  );
};