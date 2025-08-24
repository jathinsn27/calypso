import React, { useState, useEffect } from 'react';
import { Bell, Check, X, ArrowRight, AlertTriangle, Info, Clock } from 'lucide-react';
import toast from 'react-hot-toast';

interface NotificationButton {
  label: string;
  action: string;
  value?: any;
}

interface Notification {
  id: string;
  title: string;
  message: string;
  type: 'task' | 'event' | 'emergency' | 'reminder' | 'system';
  priority: 'low' | 'medium' | 'high' | 'critical';
  actionable: boolean;
  buttons: NotificationButton[];
  relatedEntityId?: string;
  relatedEntityType?: string;
  createdAt: string;
  status: 'unread' | 'read' | 'responded';
}

interface NotificationCenterProps {
  userId: string;
  userRole: 'parent' | 'child';
  onNotificationAction?: (notificationId: string, action: string, value?: any) => void;
}

export const NotificationCenter: React.FC<NotificationCenterProps> = ({
  userId,
  userRole,
  onNotificationAction
}) => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isLoading, setIsLoading] = useState(false);

  // Mock notifications for demonstration
  useEffect(() => {
    const mockNotifications: Notification[] = [
      {
        id: '1',
        title: 'Emergency Pickup Required',
        message: 'Emma needs to be picked up from school due to illness. Urgent action needed.',
        type: 'emergency',
        priority: 'critical',
        actionable: true,
        buttons: [
          { label: 'Accept', action: 'accept' },
          { label: 'Delegate', action: 'delegate' },
          { label: 'AI Decide', action: 'ai_decide' }
        ],
        relatedEntityId: 'event_123',
        relatedEntityType: 'event',
        createdAt: new Date().toISOString(),
        status: 'unread'
      },
      {
        id: '2',
        title: 'Weekly Chore Assignment',
        message: 'Time to distribute this week\'s household chores fairly among family members.',
        type: 'task',
        priority: 'medium',
        actionable: true,
        buttons: [
          { label: 'Review', action: 'review' },
          { label: 'Auto-Assign', action: 'auto_assign' }
        ],
        createdAt: new Date(Date.now() - 1000 * 60 * 30).toISOString(), // 30 minutes ago
        status: 'unread'
      },
      {
        id: '3',
        title: 'Homework Help Needed',
        message: 'Emma needs help with math homework. Subject: Algebra, Complexity: Medium',
        type: 'task',
        priority: 'high',
        actionable: true,
        buttons: [
          { label: 'I\'ll Help', action: 'help' },
          { label: 'AI Tutor', action: 'ai_tutor' },
          { label: 'Schedule Tutor', action: 'schedule_tutor' }
        ],
        createdAt: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(), // 2 hours ago
        status: 'unread'
      }
    ];

    setNotifications(mockNotifications);
    setUnreadCount(mockNotifications.filter(n => n.status === 'unread').length);
  }, []);

  const handleNotificationAction = async (notificationId: string, action: string, value?: any) => {
    try {
      setIsLoading(true);
      
      // Call the callback
      onNotificationAction?.(notificationId, action, value);
      
      // Update notification status
      setNotifications(prev => prev.map(n => 
        n.id === notificationId 
          ? { ...n, status: 'responded' as const }
          : n
      ));
      
      // Update unread count
      setUnreadCount(prev => Math.max(0, prev - 1));
      
      // Show success toast
      toast.success(`Action "${action}" completed successfully`);
      
    } catch (error) {
      console.error('Error handling notification action:', error);
      toast.error('Failed to complete action. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const markAsRead = (notificationId: string) => {
    setNotifications(prev => prev.map(n => 
      n.id === notificationId 
        ? { ...n, status: 'read' as const }
        : n
    ));
    
    if (notifications.find(n => n.id === notificationId)?.status === 'unread') {
      setUnreadCount(prev => Math.max(0, prev - 1));
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'critical': return 'text-red-600 bg-red-100';
      case 'high': return 'text-orange-600 bg-orange-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'low': return 'text-green-600 bg-green-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'emergency': return <AlertTriangle size={16} className="text-red-500" />;
      case 'task': return <Check size={16} className="text-blue-500" />;
      case 'event': return <Calendar size={16} className="text-purple-500" />;
      case 'reminder': return <Clock size={16} className="text-yellow-500" />;
      default: return <Info size={16} className="text-gray-500" />;
    }
  };

  const formatTimeAgo = (timestamp: string) => {
    const now = new Date();
    const created = new Date(timestamp);
    const diffMs = now.getTime() - created.getTime();
    const diffMins = Math.floor(diffMs / (1000 * 60));
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    return `${diffDays}d ago`;
  };

  return (
    <div className="relative">
      {/* Notification Bell */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="relative p-2 text-gray-600 hover:text-gray-800 transition-colors"
      >
        <Bell size={24} />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        )}
      </button>

      {/* Notification Panel */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-96 bg-white rounded-lg shadow-xl border border-gray-200 z-50 max-h-96 overflow-y-auto">
          <div className="p-4 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-800">Notifications</h3>
              <button
                onClick={() => setIsOpen(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <X size={20} />
              </button>
            </div>
            {unreadCount > 0 && (
              <p className="text-sm text-gray-600 mt-1">
                {unreadCount} unread notification{unreadCount !== 1 ? 's' : ''}
              </p>
            )}
          </div>

          <div className="p-2">
            {notifications.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <Bell size={32} className="mx-auto mb-2 opacity-50" />
                <p>No notifications</p>
              </div>
            ) : (
              notifications.map((notification) => (
                <div
                  key={notification.id}
                  className={`p-3 rounded-lg mb-2 transition-colors ${
                    notification.status === 'unread' 
                      ? 'bg-blue-50 border-l-4 border-blue-400' 
                      : 'bg-gray-50 border-l-4 border-gray-300'
                  }`}
                  onMouseEnter={() => {
                    if (notification.status === 'unread') {
                      markAsRead(notification.id);
                    }
                  }}
                >
                  {/* Notification Header */}
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      {getTypeIcon(notification.type)}
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getPriorityColor(notification.priority)}`}>
                        {notification.priority}
                      </span>
                    </div>
                    <span className="text-xs text-gray-500">
                      {formatTimeAgo(notification.createdAt)}
                    </span>
                  </div>

                  {/* Notification Content */}
                  <h4 className="font-medium text-gray-800 mb-1">
                    {notification.title}
                  </h4>
                  <p className="text-sm text-gray-600 mb-3">
                    {notification.message}
                  </p>

                  {/* Action Buttons */}
                  {notification.actionable && notification.buttons.length > 0 && (
                    <div className="flex flex-wrap gap-2">
                      {notification.buttons.map((button, index) => (
                        <button
                          key={index}
                          onClick={() => handleNotificationAction(notification.id, button.action, button.value)}
                          disabled={isLoading}
                          className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
                            button.action === 'accept' || button.action === 'help'
                              ? 'bg-green-100 text-green-700 hover:bg-green-200'
                              : button.action === 'delegate' || button.action === 'ai_decide'
                              ? 'bg-blue-100 text-blue-700 hover:bg-blue-200'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          } disabled:opacity-50 disabled:cursor-not-allowed`}
                        >
                          {button.label}
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Status Indicator */}
                  <div className="mt-2 text-xs text-gray-500">
                    Status: {notification.status}
                  </div>
                </div>
              ))
            )}
          </div>

          {/* Footer */}
          <div className="p-3 border-t border-gray-200 bg-gray-50">
            <button
              onClick={() => {
                // Mark all as read
                setNotifications(prev => prev.map(n => ({ ...n, status: 'read' as const })));
                setUnreadCount(0);
              }}
              className="text-sm text-blue-600 hover:text-blue-800"
            >
              Mark all as read
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

// Missing Calendar icon import
import { Calendar } from 'lucide-react';
