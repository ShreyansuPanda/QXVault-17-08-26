import * as React from "react";

interface SidebarSectionProps {
  title: string;
  children: React.ReactNode;
  isCollapsed?: boolean;
}

export const SidebarSection = ({
  title,
  children,
  isCollapsed = false,
}: SidebarSectionProps) => {
  return (
    <div className="mb-4">
      {!isCollapsed && (
        <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
          {title}
        </h3>
      )}
      <div className="space-y-1">{children}</div>
    </div>
  );
};