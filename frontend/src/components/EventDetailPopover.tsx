import React, { useState, useLayoutEffect, useRef } from 'react';
import type { CalendarEvent, FamilyMember } from '@/types';
import { THEME_MAP, FAMILY_MEMBERS } from '@/constants';
import { CloseIcon, ClockIcon, UsersIcon } from '@/components/Icons';
import { formatDate, formatTime } from '@/utils/eventLayout';

interface EventDetailPopoverProps {
  selection: {
    event: CalendarEvent;
    target: HTMLElement;
  };
  owner: FamilyMember;
  onClose: () => void;
  onEventUpdate?: (updatedEvent: CalendarEvent) => void;
  onEventDelete?: (eventId: string) => void;
  containerRef: React.RefObject<HTMLElement>;
}

export const EventDetailPopover: React.FC<EventDetailPopoverProps> = ({ 
  selection, 
  owner, 
  onClose,
  onEventUpdate,
  onEventDelete,
  containerRef 
}) => {
  const { event, target } = selection;
  const popoverRef = useRef<HTMLDivElement>(null);
  const [style, setStyle] = useState<React.CSSProperties>({ opacity: 0 });
  const [isEditing, setIsEditing] = useState(false);
  const [editForm, setEditForm] = useState({
    title: event.title,
    description: event.description || '',
    location: event.location || '',
    start: event.start.toISOString().slice(0, 16), // Format for datetime-local input
    end: event.end.toISOString().slice(0, 16),
    ownerId: event.ownerId
  });

  useLayoutEffect(() => {
    if (!target || !popoverRef.current || !containerRef.current) return;

    const targetRect = target.getBoundingClientRect();
    const containerRect = containerRef.current.getBoundingClientRect();
    const popoverRect = popoverRef.current.getBoundingClientRect();

    const spaceRight = containerRect.right - (targetRect.right + 8);
    const spaceLeft = targetRect.left - containerRect.left - 8;
    
    let left = targetRect.right - containerRect.left + 8; // Position to the right by default
    
    if (spaceRight < popoverRect.width && spaceLeft > spaceRight) {
      left = targetRect.left - containerRect.left - popoverRect.width - 8; // Position to the left if not enough space on right
    }
    
    let top = targetRect.top - containerRect.top;
    // Keep it vertically within the container
    if (top + popoverRect.height > containerRect.height) {
      top = containerRect.height - popoverRect.height - 8;
    }
    if (top < 0) {
      top = 8;
    }

    setStyle({
      position: 'absolute',
      top: `${top}px`,
      left: `${left}px`,
      opacity: 1,
    });
  }, [selection, containerRef]);

  const handleSave = () => {
    if (!onEventUpdate) return;
    
    const updatedEvent: CalendarEvent = {
      ...event,
      title: editForm.title,
      description: editForm.description,
      location: editForm.location,
      start: new Date(editForm.start),
      end: new Date(editForm.end),
      ownerId: editForm.ownerId,
      participants: editForm.ownerId !== event.ownerId 
        ? [FAMILY_MEMBERS.find(fm => fm.id === editForm.ownerId)!]
        : event.participants
    };
    
    onEventUpdate(updatedEvent);
    setIsEditing(false);
  };

  const handleDelete = () => {
    if (!onEventDelete) return;
    if (confirm('Are you sure you want to delete this event?')) {
      onEventDelete(event.id);
      onClose();
    }
  };

  const handleCancel = () => {
    setEditForm({
      title: event.title,
      description: event.description || '',
      location: event.location || '',
      start: event.start.toISOString().slice(0, 16),
      end: event.end.toISOString().slice(0, 16),
      ownerId: event.ownerId
    });
    setIsEditing(false);
  };
  
  const theme = THEME_MAP[owner.color];
  const currentOwner = FAMILY_MEMBERS.find(fm => fm.id === editForm.ownerId) || owner;

  return (
    <div 
      ref={popoverRef}
      style={style}
      className={`z-10 bg-slate-50 rounded-2xl shadow-xl shadow-black/15 transform transition-all duration-200 animate-fade-in-scale-up flex border border-slate-200/80 ${isEditing ? 'w-96' : 'w-80'}`}
      onClick={e => e.stopPropagation()} // Prevent closing when clicking inside
    >
      <div className={`w-1.5 ${theme.main} rounded-l-2xl`}></div>
      <div className="p-6 flex-1">
        <div className="flex justify-between items-start mb-4">
          {isEditing ? (
            <input
              type="text"
              value={editForm.title}
              onChange={(e) => setEditForm(prev => ({ ...prev, title: e.target.value }))}
              className="text-xl font-bold text-slate-800 bg-white border border-slate-300 rounded px-2 py-1 flex-1 mr-2"
              placeholder="Event title"
            />
          ) : (
            <h2 className="text-xl font-bold text-slate-800 pr-6">{event.title}</h2>
          )}
          <button onClick={onClose} className="text-slate-400 hover:text-slate-800 transition-colors flex-shrink-0">
            <CloseIcon className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-4">
          {isEditing ? (
            <>
              <div className="flex items-center text-slate-600">
                <ClockIcon className="w-5 h-5 mr-3 text-slate-400 flex-shrink-0"/>
                <div className="flex-1 space-y-2">
                  <input
                    type="datetime-local"
                    value={editForm.start}
                    onChange={(e) => setEditForm(prev => ({ ...prev, start: e.target.value }))}
                    className="w-full text-sm bg-white border border-slate-300 rounded px-2 py-1"
                  />
                  <input
                    type="datetime-local"
                    value={editForm.end}
                    onChange={(e) => setEditForm(prev => ({ ...prev, end: e.target.value }))}
                    className="w-full text-sm bg-white border border-slate-300 rounded px-2 py-1"
                  />
                </div>
              </div>

              <div className="flex items-center text-slate-600">
                <div className="w-5 h-5 mr-3 flex items-center justify-center flex-shrink-0">
                  <img src={currentOwner.avatarUrl} alt={currentOwner.name} className="w-5 h-5 rounded-full" />
                </div>
                <select
                  value={editForm.ownerId}
                  onChange={(e) => setEditForm(prev => ({ ...prev, ownerId: e.target.value }))}
                  className="flex-1 text-sm bg-white border border-slate-300 rounded px-2 py-1"
                >
                  {FAMILY_MEMBERS.map(member => (
                    <option key={member.id} value={member.id}>{member.name}</option>
                  ))}
                </select>
              </div>
            </>
          ) : (
            <>
              <div className="flex items-center text-slate-600">
                <ClockIcon className="w-5 h-5 mr-3 text-slate-400 flex-shrink-0"/>
                <div>
                  <p className="font-medium text-sm text-slate-700">{formatDate(event.start)}</p>
                  <p className="text-xs">{`${formatTime(event.start)} – ${formatTime(event.end)}`}</p>
                </div>
              </div>

              <div className="flex items-center text-slate-600">
                <div className="w-5 h-5 mr-3 flex items-center justify-center flex-shrink-0">
                  <img src={owner.avatarUrl} alt={owner.name} className="w-5 h-5 rounded-full" />
                </div>
                <p className="font-medium text-sm text-slate-700">{owner.name}</p>
              </div>
            </>
          )}
          
          {event.participants && event.participants.length > 0 && (
            <div className="flex items-start text-slate-600">
              <UsersIcon className="w-5 h-5 mr-3 text-slate-400 mt-0.5 flex-shrink-0"/>
              <div>
                <p className="font-medium text-sm mb-2 text-slate-700">Participants</p>
                <div className="flex flex-wrap items-center gap-2">
                  {event.participants.map(p => (
                    <img 
                      key={p.id} 
                      src={p.avatarUrl} 
                      alt={p.name}
                      title={p.name}
                      className="w-7 h-7 rounded-full border-2 border-white"
                    />
                  ))}
                </div>
              </div>
            </div>
          )}
          
          {(event.description || isEditing) && (
            <div className="text-slate-600">
              <p className="font-medium text-sm mb-1 text-slate-700">Description</p>
              {isEditing ? (
                <textarea
                  value={editForm.description}
                  onChange={(e) => setEditForm(prev => ({ ...prev, description: e.target.value }))}
                  className="w-full text-sm bg-white border border-slate-300 rounded px-2 py-1 resize-none h-20"
                  placeholder="Event description (optional)"
                />
              ) : (
                <p className="text-sm">{event.description}</p>
              )}
            </div>
          )}
          
          {(event.location || isEditing) && (
            <div className="text-slate-600">
              <p className="font-medium text-sm mb-1 text-slate-700">Location</p>
              {isEditing ? (
                <input
                  type="text"
                  value={editForm.location}
                  onChange={(e) => setEditForm(prev => ({ ...prev, location: e.target.value }))}
                  className="w-full text-sm bg-white border border-slate-300 rounded px-2 py-1"
                  placeholder="Event location (optional)"
                />
              ) : (
                <p className="text-sm">{event.location}</p>
              )}
            </div>
          )}

          {/* Action Buttons */}
          <div className="pt-4 border-t border-slate-200">
            {isEditing ? (
              <div className="flex space-x-2">
                <button
                  onClick={handleSave}
                  className="flex-1 px-3 py-2 bg-blue-500 text-white text-sm rounded-lg hover:bg-blue-600 transition-colors"
                >
                  Save Changes
                </button>
                <button
                  onClick={handleCancel}
                  className="px-3 py-2 bg-gray-500 text-white text-sm rounded-lg hover:bg-gray-600 transition-colors"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <div className="flex space-x-2">
                <button
                  onClick={() => setIsEditing(true)}
                  className="flex-1 px-3 py-2 bg-slate-600 text-white text-sm rounded-lg hover:bg-slate-700 transition-colors"
                >
                  ✏️ Edit Event
                </button>
                {onEventDelete && (
                  <button
                    onClick={handleDelete}
                    className="px-3 py-2 bg-red-500 text-white text-sm rounded-lg hover:bg-red-600 transition-colors"
                  >
                    🗑️ Delete
                  </button>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};