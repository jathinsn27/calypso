import React, { createContext, useContext, useState, ReactNode } from 'react';
import { FAMILY_MEMBERS } from '@/constants';
import type { FamilyMember } from '@/types';

interface UserContextType {
  currentUser: FamilyMember;
  setCurrentUser: (user: FamilyMember) => void;
}

const UserContext = createContext<UserContextType | undefined>(undefined);

export const useUser = () => {
  const context = useContext(UserContext);
  if (!context) {
    throw new Error('useUser must be used within a UserProvider');
  }
  return context;
};

interface UserProviderProps {
  children: ReactNode;
}

export const UserProvider: React.FC<UserProviderProps> = ({ children }) => {
  // Default to Dad's view
  const [currentUser, setCurrentUser] = useState<FamilyMember>(FAMILY_MEMBERS[0]);

  return (
    <UserContext.Provider value={{ currentUser, setCurrentUser }}>
      {children}
    </UserContext.Provider>
  );
};
