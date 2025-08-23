"use client";

import { useState } from "react";

export function ChildInterface() {
  const [message, setMessage] = useState("");
  const [chatHistory, setChatHistory] = useState<Array<{role: string; message: string; time: string}>>([
    { role: "system", message: "Hi Maya! How's your day going?", time: "2:30 PM" },
  ]);
  const [quickActions] = useState([
    "Practice cancelled",
    "Running late",
    "Need pickup now",
    "Activity finished",
  ]);

  const handleSendMessage = () => {
    if (!message.trim()) return;

    const now = new Date();
    const timeString = now.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });

    // Add user message
    setChatHistory([...chatHistory, {
      role: "child",
      message: message,
      time: timeString
    }]);

    // Simulate system response
    setTimeout(() => {
      let response = "Got it! I'll let your parents know.";
      
      if (message.toLowerCase().includes("cancel")) {
        response = "I understand your activity is cancelled. Checking who can pick you up...";
      } else if (message.toLowerCase().includes("late")) {
        response = "No problem! I'll update the pickup time. Stay safe!";
      } else if (message.toLowerCase().includes("finished") || message.toLowerCase().includes("done")) {
        response = "Great job! Someone will be there to pick you up soon.";
      }

      setChatHistory(prev => [...prev, {
        role: "system",
        message: response,
        time: new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })
      }]);
    }, 1000);

    setMessage("");
  };

  const handleQuickAction = (action: string) => {
    setMessage(action);
    handleSendMessage();
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Child Interface - Maya</h2>

      {/* Status Card */}
      <div className="bg-gradient-to-r from-purple-100 to-pink-100 rounded-lg p-6 mb-6">
        <h3 className="font-semibold mb-2">Your Schedule Today</h3>
        <div className="space-y-2">
          <div className="bg-white bg-opacity-70 rounded p-3">
            <p className="font-medium">⚽ Soccer Practice</p>
            <p className="text-sm text-gray-600">3:30 PM - City Sports Complex</p>
            <p className="text-sm text-green-600 font-medium">Dad will pick you up</p>
          </div>
        </div>
      </div>

      {/* Chat Interface */}
      <div className="bg-white rounded-lg shadow-lg">
        <div className="border-b p-4">
          <h3 className="font-semibold">Talk to FamilyFlow</h3>
        </div>

        {/* Chat History */}
        <div className="h-64 overflow-y-auto p-4 space-y-3">
          {chatHistory.map((chat, index) => (
            <div key={index} className={`flex ${chat.role === "child" ? "justify-end" : "justify-start"}`}>
              <div className={`max-w-xs px-4 py-2 rounded-lg ${
                chat.role === "child" 
                  ? "bg-blue-500 text-white" 
                  : "bg-gray-100 text-gray-800"
              }`}>
                <p className="text-sm">{chat.message}</p>
                <p className="text-xs mt-1 opacity-70">{chat.time}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Quick Actions */}
        <div className="border-t p-4">
          <p className="text-sm text-gray-600 mb-2">Quick Actions:</p>
          <div className="flex flex-wrap gap-2 mb-4">
            {quickActions.map((action) => (
              <button
                key={action}
                onClick={() => handleQuickAction(action)}
                className="px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded-full text-sm transition-colors"
              >
                {action}
              </button>
            ))}
          </div>

          {/* Message Input */}
          <div className="flex space-x-2">
            <input
              type="text"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
              placeholder="Type your message..."
              className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={handleSendMessage}
              className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            >
              Send
            </button>
          </div>
        </div>
      </div>

      {/* Emergency Button */}
      <div className="mt-6 text-center">
        <button className="px-8 py-3 bg-red-500 text-white font-semibold rounded-lg hover:bg-red-600 transition-colors">
          🚨 Emergency - Need Help Now
        </button>
      </div>
    </div>
  );
}