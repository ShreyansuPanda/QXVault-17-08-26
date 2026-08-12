import * as React from "react";

interface PageContainerProps {
  children: React.ReactNode;
}

export const PageContainer = ({ children }: PageContainerProps) => {
  return <div className="flex-1 overflow-y-auto p-4">{children}</div>;
};