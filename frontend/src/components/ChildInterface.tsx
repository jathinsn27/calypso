import React, { useState, useEffect } from 'react';
import { Star, Trophy, Gift, Target, CheckCircle, XCircle, Play, Pause } from 'lucide-react';
import toast from 'react-hot-toast';

interface Chore {
  id: string;
  title: string;
  description: string;
  points: number;
  category: string;
  dueDate: string;
  status: 'pending' | 'in_progress' | 'completed' | 'declined';
  estimatedDuration: number; // in minutes
}

interface ChildStats {
  totalPoints: number;
  level: number;
  choresCompleted: number;
  streak: number;
  rank: string;
}

interface ChildInterfaceProps {
  childId: string;
  childName: string;
  onChoreAction?: (choreId: string, action: 'accept' | 'decline' | 'complete') => void;
}

export const ChildInterface: React.FC<ChildInterfaceProps> = ({
  childId,
  childName,
  onChoreAction
}) => {
  const [chores, setChores] = useState<Chore[]>([]);
  const [stats, setStats] = useState<ChildStats>({
    totalPoints: 1250,
    level: 8,
    choresCompleted: 47,
    streak: 12,
    rank: 'Champion'
  });
  const [showChoreModal, setShowChoreModal] = useState(false);
  const [currentChore, setCurrentChore] = useState<Chore | null>(null);
  const [isTimerRunning, setIsTimerRunning] = useState(false);
  const [timerSeconds, setTimerSeconds] = useState(0);
  const [activeChoreId, setActiveChoreId] = useState<string | null>(null);

  // Mock chores data
  useEffect(() => {
    const mockChores: Chore[] = [
      {
        id: '1',
        title: 'Clean Your Room',
        description: 'Tidy up your room, make the bed, and organize your toys',
        points: 50,
        category: 'cleaning',
        dueDate: new Date(Date.now() + 1000 * 60 * 60 * 24).toISOString(), // Tomorrow
        status: 'pending',
        estimatedDuration: 20
      },
      {
        id: '2',
        title: 'Do Math Homework',
        description: 'Complete pages 45-47 in your math workbook',
        points: 75,
        category: 'homework',
        dueDate: new Date(Date.now() + 1000 * 60 * 60 * 2).toISOString(), // 2 hours
        status: 'pending',
        estimatedDuration: 30
      },
      {
        id: '3',
        title: 'Set the Table',
        description: 'Help set the dinner table with plates, utensils, and napkins',
        points: 25,
        category: 'helping',
        dueDate: new Date(Date.now() + 1000 * 60 * 60).toISOString(), // 1 hour
        status: 'pending',
        estimatedDuration: 10
      }
    ];

    setChores(mockChores);
  }, []);

  // Timer effect
  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    if (isTimerRunning && timerSeconds > 0) {
      interval = setInterval(() => {
        setTimerSeconds(prev => {
          if (prev <= 1) {
            setIsTimerRunning(false);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isTimerRunning, timerSeconds]);

  const handleChoreAction = (choreId: string, action: 'accept' | 'decline' | 'complete') => {
    const chore = chores.find(c => c.id === choreId);
    if (!chore) return;

    if (action === 'accept') {
      setChores(prev => prev.map(c => 
        c.id === choreId ? { ...c, status: 'in_progress' as const } : c
      ));
      
      // Start timer for the chore
      setCurrentChore(chore);
      setActiveChoreId(choreId);
      setTimerSeconds(chore.estimatedDuration * 60);
      setShowChoreModal(true);
      
      toast.success(`Accepted: ${chore.title}`);
      
    } else if (action === 'decline') {
      setChores(prev => prev.map(c => 
        c.id === choreId ? { ...c, status: 'declined' as const } : c
      ));
      
      toast.error(`Declined: ${chore.title}`);
    } else if (action === 'complete') {
      setChores(prev => prev.map(c => 
        c.id === choreId ? { ...c, status: 'completed' as const } : c
      ));
      
      // Update stats
      setStats(prev => ({
        ...prev,
        totalPoints: prev.totalPoints + chore.points,
        choresCompleted: prev.choresCompleted + 1,
        streak: prev.streak + 1
      }));
      
      setShowChoreModal(false);
      setActiveChoreId(null);
      setIsTimerRunning(false);
      setTimerSeconds(0);
      
      toast.success(`Completed: ${chore.title} (+${chore.points} points!)`);
    }

    onChoreAction?.(choreId, action);
  };

  const startTimer = () => {
    setIsTimerRunning(true);
  };

  const pauseTimer = () => {
    setIsTimerRunning(false);
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'cleaning': return '🧹';
      case 'homework': return '📚';
      case 'helping': return '🤝';
      case 'outdoor': return '🌳';
      default: return '📋';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'text-green-600 bg-green-100';
      case 'in_progress': return 'text-blue-600 bg-blue-100';
      case 'declined': return 'text-red-600 bg-red-100';
      default: return 'text-yellow-600 bg-yellow-100';
    }
  };

  const pendingChores = chores.filter(c => c.status === 'pending');
  const activeChores = chores.filter(c => c.status === 'in_progress');
  const completedChores = chores.filter(c => c.status === 'completed');

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 p-6">
      {/* Header with Stats */}
      <div className="bg-white rounded-2xl shadow-lg p-6 mb-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">Hi, {childName}! 👋</h1>
            <p className="text-gray-600">Ready for some fun tasks?</p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-yellow-500">{stats.totalPoints}</div>
            <div className="text-sm text-gray-600">Total Points</div>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-3 bg-blue-50 rounded-lg">
            <div className="text-2xl font-bold text-blue-600">{stats.level}</div>
            <div className="text-sm text-gray-600">Level</div>
          </div>
          <div className="text-center p-3 bg-green-50 rounded-lg">
            <div className="text-2xl font-bold text-green-600">{stats.choresCompleted}</div>
            <div className="text-sm text-gray-600">Completed</div>
          </div>
          <div className="text-center p-3 bg-orange-50 rounded-lg">
            <div className="text-2xl font-bold text-orange-600">{stats.streak}</div>
            <div className="text-sm text-gray-600">Day Streak</div>
          </div>
          <div className="text-center p-3 bg-purple-50 rounded-lg">
            <div className="text-2xl font-bold text-purple-600">{stats.rank}</div>
            <div className="text-sm text-gray-600">Rank</div>
          </div>
        </div>
      </div>

      {/* Pending Chores */}
      {pendingChores.length > 0 && (
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
            <Target className="mr-2 text-blue-500" />
            New Tasks Available
          </h2>
          <div className="space-y-4">
            {pendingChores.map((chore) => (
              <div key={chore.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-2">
                      <span className="text-2xl">{getCategoryIcon(chore.category)}</span>
                      <h3 className="font-semibold text-gray-800">{chore.title}</h3>
                      <span className="px-2 py-1 bg-yellow-100 text-yellow-700 text-xs rounded-full">
                        +{chore.points} pts
                      </span>
                    </div>
                    <p className="text-gray-600 text-sm mb-3">{chore.description}</p>
                    <div className="flex items-center space-x-4 text-xs text-gray-500">
                      <span>⏱️ {chore.estimatedDuration} min</span>
                      <span>📅 Due: {new Date(chore.dueDate).toLocaleDateString()}</span>
                    </div>
                  </div>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handleChoreAction(chore.id, 'accept')}
                      className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors flex items-center"
                    >
                      <CheckCircle size={16} className="mr-1" />
                      Accept
                    </button>
                    <button
                      onClick={() => handleChoreAction(chore.id, 'decline')}
                      className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors flex items-center"
                    >
                      <XCircle size={16} className="mr-1" />
                      Decline
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Active Chores */}
      {activeChores.length > 0 && (
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
            <Play className="mr-2 text-green-500" />
            Tasks in Progress
          </h2>
          <div className="space-y-4">
            {activeChores.map((chore) => (
              <div key={chore.id} className="border border-green-200 rounded-lg p-4 bg-green-50">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-2">
                      <span className="text-2xl">{getCategoryIcon(chore.category)}</span>
                      <h3 className="font-semibold text-gray-800">{chore.title}</h3>
                      <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full">
                        In Progress
                      </span>
                    </div>
                    <p className="text-gray-600 text-sm mb-3">{chore.description}</p>
                    <div className="flex items-center space-x-4 text-xs text-gray-500">
                      <span>⏱️ {chore.estimatedDuration} min</span>
                      <span>📅 Due: {new Date(chore.dueDate).toLocaleDateString()}</span>
                    </div>
                  </div>
                  <button
                    onClick={() => handleChoreAction(chore.id, 'complete')}
                    className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors flex items-center"
                  >
                    <CheckCircle size={16} className="mr-1" />
                    Complete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Completed Chores */}
      {completedChores.length > 0 && (
        <div className="bg-white rounded-2xl shadow-lg p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
            <Trophy className="mr-2 text-yellow-500" />
            Recently Completed
          </h2>
          <div className="space-y-3">
            {completedChores.slice(0, 5).map((chore) => (
              <div key={chore.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <span className="text-2xl">{getCategoryIcon(chore.category)}</span>
                  <div>
                    <h4 className="font-medium text-gray-800">{chore.title}</h4>
                    <p className="text-sm text-gray-600">+{chore.points} points</p>
                  </div>
                </div>
                <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full">
                  Completed
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Chore Timer Modal */}
      {showChoreModal && currentChore && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl p-8 max-w-md w-full mx-4">
            <div className="text-center">
              <div className="text-4xl mb-4">{getCategoryIcon(currentChore.category)}</div>
              <h3 className="text-xl font-bold text-gray-800 mb-2">{currentChore.title}</h3>
              <p className="text-gray-600 mb-6">{currentChore.description}</p>
              
              {/* Timer Display */}
              <div className="text-6xl font-mono text-blue-600 mb-6">
                {formatTime(timerSeconds)}
              </div>
              
              {/* Timer Controls */}
              <div className="flex justify-center space-x-4 mb-6">
                {!isTimerRunning ? (
                  <button
                    onClick={startTimer}
                    className="px-6 py-3 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors flex items-center"
                  >
                    <Play size={20} className="mr-2" />
                    Start
                  </button>
                ) : (
                  <button
                    onClick={pauseTimer}
                    className="px-6 py-3 bg-yellow-500 text-white rounded-lg hover:bg-yellow-600 transition-colors flex items-center"
                  >
                    <Pause size={20} className="mr-2" />
                    Pause
                  </button>
                )}
              </div>
              
              {/* Action Buttons */}
              <div className="flex space-x-3">
                <button
                  onClick={() => setShowChoreModal(false)}
                  className="flex-1 px-4 py-2 bg-gray-300 text-gray-700 rounded-lg hover:bg-gray-400 transition-colors"
                >
                  Close
                </button>
                <button
                  onClick={() => handleChoreAction(currentChore.id, 'complete')}
                  className="flex-1 px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
                >
                  Complete Task
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
