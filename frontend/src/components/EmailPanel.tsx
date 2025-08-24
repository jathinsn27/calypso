import React, { useState, useEffect } from 'react';
import { 
  getAllFamilyEmailSummaries, 
  getMemberEmailSummary, 
  testEmailNotification,
  getEmailServiceStatus,
  type EmailSummary 
} from '@/services/api';

interface EmailPanelProps {
  isOpen: boolean;
  onClose: () => void;
  familyMembers: Array<{id: string; name: string; avatarUrl: string; color: string}>;
}

interface FamilyEmailSummaries {
  [member: string]: EmailSummary;
}

export const EmailPanel: React.FC<EmailPanelProps> = ({
  isOpen,
  onClose,
  familyMembers
}) => {
  const [emailSummaries, setEmailSummaries] = useState<FamilyEmailSummaries>({});
  const [isLoading, setIsLoading] = useState(false);
  const [selectedMember, setSelectedMember] = useState<string>('all');
  const [emailServiceStatus, setEmailServiceStatus] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const memberMapping = {
    'mom': 'Sarah (Mom)',
    'dad': 'Mike (Dad)', 
    'emma': 'Emma',
    'alex': 'Alex'
  };

  useEffect(() => {
    if (isOpen) {
      checkEmailServiceStatus();
      loadEmailSummaries();
    }
  }, [isOpen]);

  const checkEmailServiceStatus = async () => {
    try {
      const status = await getEmailServiceStatus();
      setEmailServiceStatus(status);
      setError(null);
    } catch (err) {
      console.error('Email service status check failed:', err);
      setError('Email service not available. Check AgentMail configuration.');
    }
  };

  const loadEmailSummaries = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await getAllFamilyEmailSummaries();
      if (response.summaries) {
        setEmailSummaries(response.summaries);
      }
    } catch (err) {
      console.error('Failed to load email summaries:', err);
      setError('Failed to load email summaries. Check your AgentMail configuration.');
    } finally {
      setIsLoading(false);
    }
  };

  const loadMemberSummary = async (member: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const summary = await getMemberEmailSummary(member);
      setEmailSummaries(prev => ({
        ...prev,
        [member]: summary
      }));
    } catch (err) {
      console.error(`Failed to load summary for ${member}:`, err);
      setError(`Failed to load summary for ${memberMapping[member as keyof typeof memberMapping] || member}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleTestEmail = async () => {
    setIsLoading(true);
    try {
      const result = await testEmailNotification();
      alert(`Test email sent! ${result.message}`);
      // Refresh summaries after test
      await loadEmailSummaries();
    } catch (err) {
      console.error('Test email failed:', err);
      alert('Test email failed. Check console for details.');
    } finally {
      setIsLoading(false);
    }
  };

  const getUrgentCount = () => {
    return Object.values(emailSummaries).reduce((total, summary) => 
      total + (summary.urgent_items?.length || 0), 0
    );
  };

  const getTotalUnread = () => {
    return Object.values(emailSummaries).reduce((total, summary) => 
      total + (summary.unread_count || 0), 0
    );
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" onClick={onClose}>
      <div 
        className="bg-white rounded-2xl shadow-xl w-[800px] max-w-[90vw] max-h-[90vh] overflow-hidden"
        onClick={e => e.stopPropagation()}
      >
        {/* Header */}
        <div className="bg-gray-900 text-white p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h2 className="text-xl font-bold">📧 Family Email Center</h2>
            {emailServiceStatus && (
              <span className="px-2 py-1 bg-green-500 text-xs rounded-full">
                {emailServiceStatus.status}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={handleTestEmail}
              disabled={isLoading}
              className="px-3 py-1 bg-blue-500 hover:bg-blue-600 text-sm rounded transition-colors disabled:bg-gray-500"
            >
              🧪 Test Email
            </button>
            <button
              onClick={loadEmailSummaries}
              disabled={isLoading}
              className="px-3 py-1 bg-green-500 hover:bg-green-600 text-sm rounded transition-colors disabled:bg-gray-500"
            >
              🔄 Refresh
            </button>
            <button onClick={onClose} className="text-gray-400 hover:text-white transition-colors">
              ✕
            </button>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 p-3 mx-4 mt-4 rounded">
            <strong>⚠️ Error:</strong> {error}
          </div>
        )}

        {/* Summary Stats */}
        <div className="p-4 border-b border-gray-200">
          <div className="grid grid-cols-4 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-blue-600">{Object.keys(emailSummaries).length}</div>
              <div className="text-sm text-gray-600">Active Inboxes</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-orange-600">{getTotalUnread()}</div>
              <div className="text-sm text-gray-600">Unread Emails</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-red-600">{getUrgentCount()}</div>
              <div className="text-sm text-gray-600">Urgent Items</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-green-600">
                {Object.values(emailSummaries).filter(s => s.calendar_related?.length > 0).length}
              </div>
              <div className="text-sm text-gray-600">Calendar Related</div>
            </div>
          </div>
        </div>

        {/* Member Selection */}
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center gap-2 flex-wrap">
            <button
              onClick={() => setSelectedMember('all')}
              className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
                selectedMember === 'all' 
                  ? 'bg-blue-500 text-white' 
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              👨‍👩‍👧‍👦 All Family
            </button>
            {Object.keys(memberMapping).map(member => (
              <button
                key={member}
                onClick={() => setSelectedMember(member)}
                className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
                  selectedMember === member 
                    ? 'bg-blue-500 text-white' 
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                {memberMapping[member as keyof typeof memberMapping]}
                {emailSummaries[member] && emailSummaries[member].unread_count > 0 && (
                  <span className="ml-1 bg-red-500 text-white text-xs rounded-full px-1">
                    {emailSummaries[member].unread_count}
                  </span>
                )}
              </button>
            ))}
          </div>
        </div>

        {/* Content Area */}
        <div className="h-96 overflow-y-auto p-4">
          {isLoading && (
            <div className="flex items-center justify-center h-full">
              <div className="text-gray-500">
                <div className="animate-spin w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full mx-auto mb-2"></div>
                Loading email summaries...
              </div>
            </div>
          )}

          {!isLoading && selectedMember === 'all' && (
            <div className="space-y-4">
              {Object.keys(emailSummaries).length === 0 ? (
                <div className="text-center text-gray-500 py-8">
                  <div className="text-4xl mb-2">📬</div>
                  <p>No email summaries available</p>
                  <p className="text-sm">Check your AgentMail configuration</p>
                </div>
              ) : (
                Object.entries(emailSummaries).map(([member, summary]) => (
                  <div key={member} className="bg-gray-50 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="font-semibold text-gray-800">
                        {memberMapping[member as keyof typeof memberMapping] || member}
                      </h3>
                      <span className="text-xs text-gray-500">{summary.date}</span>
                    </div>
                    
                    <div className="grid grid-cols-3 gap-2 mb-3 text-sm">
                      <div className="text-center p-2 bg-white rounded">
                        <div className="font-semibold text-orange-600">{summary.unread_count}</div>
                        <div className="text-gray-600">Unread</div>
                      </div>
                      <div className="text-center p-2 bg-white rounded">
                        <div className="font-semibold text-red-600">{summary.urgent_items?.length || 0}</div>
                        <div className="text-gray-600">Urgent</div>
                      </div>
                      <div className="text-center p-2 bg-white rounded">
                        <div className="font-semibold text-green-600">{summary.calendar_related?.length || 0}</div>
                        <div className="text-gray-600">Calendar</div>
                      </div>
                    </div>

                    {summary.urgent_items && summary.urgent_items.length > 0 && (
                      <div className="mb-3">
                        <h4 className="text-sm font-medium text-red-700 mb-1">🚨 Urgent Items:</h4>
                        <ul className="text-sm space-y-1">
                          {summary.urgent_items.slice(0, 3).map((item, idx) => (
                            <li key={idx} className="text-gray-700">• {item}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    <div className="text-sm text-gray-600 whitespace-pre-line">
                      {summary.summary_text}
                    </div>
                  </div>
                ))
              )}
            </div>
          )}

          {!isLoading && selectedMember !== 'all' && (
            <div>
              {emailSummaries[selectedMember] ? (
                <div className="space-y-4">
                  <div className="bg-blue-50 rounded-lg p-4">
                    <h3 className="text-lg font-semibold text-blue-800 mb-2">
                      {memberMapping[selectedMember as keyof typeof memberMapping]} - Email Summary
                    </h3>
                    <div className="text-sm text-blue-700 whitespace-pre-line">
                      {emailSummaries[selectedMember].summary_text}
                    </div>
                  </div>

                  {emailSummaries[selectedMember].urgent_items?.length > 0 && (
                    <div className="bg-red-50 rounded-lg p-4">
                      <h4 className="font-semibold text-red-700 mb-2">🚨 Urgent Items</h4>
                      <ul className="space-y-1">
                        {emailSummaries[selectedMember].urgent_items.map((item, idx) => (
                          <li key={idx} className="text-red-700">• {item}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {emailSummaries[selectedMember].calendar_related?.length > 0 && (
                    <div className="bg-green-50 rounded-lg p-4">
                      <h4 className="font-semibold text-green-700 mb-2">📅 Calendar Related</h4>
                      <ul className="space-y-1">
                        {emailSummaries[selectedMember].calendar_related.map((item, idx) => (
                          <li key={idx} className="text-green-700">
                            • {item.subject || 'No Subject'}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center text-gray-500 py-8">
                  <div className="text-4xl mb-2">📭</div>
                  <p>No email summary available for {memberMapping[selectedMember as keyof typeof memberMapping]}</p>
                  <button
                    onClick={() => loadMemberSummary(selectedMember)}
                    className="mt-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
                  >
                    Load Summary
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="bg-gray-50 px-4 py-3 text-center">
          <p className="text-xs text-gray-500">
            🤖 Family Email Service powered by AgentMail • 
            {emailServiceStatus?.family_members ? (
              <span className="ml-1">
                {emailServiceStatus.family_members.length} family agents configured
              </span>
            ) : (
              <span className="ml-1 text-orange-600">Check configuration</span>
            )}
          </p>
        </div>
      </div>
    </div>
  );
};