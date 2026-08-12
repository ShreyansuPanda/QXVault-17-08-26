import * as React from "react";
import { PageContainer } from "./page-container";
import { AppSidebar } from "@/components/navigation/app-sidebar";
import { TopBar } from "./top-bar";

interface AppShellProps {
  children: React.ReactNode;
}

export const AppShell = ({ children }: AppShellProps) => {
  return (
    <div className="flex min-h-screen bg-background items-stretch">
      {/* Sidebar */}
      <AppSidebar />
      <div className="flex-1 flex flex-col">
        {/* Top Bar */}
        <TopBar />
        {/* Page Container */}
        <PageContainer>{children}</PageContainer>
      </div>
    </div>
  );
};