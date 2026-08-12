"use client";

import { createContext, Dispatch, SetStateAction, useState, useEffect, useContext } from "react";

interface SidebarContextType {
  isCollapsed: boolean;
  setCollapsed: Dispatch<SetStateAction<boolean>>;
  isMobileOpen: boolean;
  setMobileOpen: Dispatch<SetStateAction<boolean>>;

  toggleCollapsed: () => void;
  toggleMobile: () => void;
}

const SidebarContext = createContext<SidebarContextType | undefined>(undefined);
export const SidebarProvider = ({
  children,
}: {
  children: React.ReactNode;
}) => {
  const [isCollapsed, setCollapsed] = useState(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem("qxvault.sidebar.collapsed");
      return saved !== null ? saved === "true" : false;
    }
    return false;
  });

  const [isMobileOpen, setMobileOpen] = useState(false);

  // Persist isCollapsed to localStorage when it changes
  useEffect(() => {
    if (typeof window !== 'undefined') {
      localStorage.setItem("qxvault.sidebar.collapsed", String(isCollapsed));
    }
  }, [isCollapsed]);

  const toggleCollapsed = () => setCollapsed(!isCollapsed);
  const toggleMobile = () => setMobileOpen(!isMobileOpen);

  const value = {
    isCollapsed,
    setCollapsed,
    isMobileOpen,
    setMobileOpen,
    toggleCollapsed,
    toggleMobile,
  };

  return (
    <SidebarContext.Provider value={value}>
      {children}
    </SidebarContext.Provider>
  );
};

export const useSidebar = () => {
  const context = useContext(SidebarContext);
  if (context === undefined) {
    throw new Error("useSidebar must be used within a SidebarProvider");
  }
  return context;
};