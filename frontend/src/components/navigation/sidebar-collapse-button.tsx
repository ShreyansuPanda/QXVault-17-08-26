import * as React from "react";
import { PanelLeftClose, PanelLeftOpen } from "lucide-react";

interface SidebarCollapseButtonProps {
  isCollapsed: boolean;
  onToggle: () => void;
}

export const SidebarCollapseButton = ({
  isCollapsed,
  onToggle,
}: SidebarCollapseButtonProps) => {
  return (
    <button
      onClick={onToggle}
      className={`
        absolute top-2 right-2 p-1 rounded hover:bg-muted/50 transition-colors
        focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring
        focus-visible:ring-offset-2
      `}
      aria-label={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
    >
      {isCollapsed ? (
        <PanelLeftOpen className="h-4 w-4" />
      ) : (
        <PanelLeftClose className="h-4 w-4" />
      )}
    </button>
  );
};