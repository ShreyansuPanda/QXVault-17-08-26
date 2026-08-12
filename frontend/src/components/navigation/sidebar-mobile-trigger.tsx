import * as React from "react";
import { Menu, X } from "lucide-react";

interface SidebarMobileTriggerProps {
  isSheetOpen: boolean;
  toggle: () => void;
}

export const SidebarMobileTrigger = ({
  isSheetOpen,
  toggle,
}: SidebarMobileTriggerProps) => {
  return (
    <button
      onClick={toggle}
      className={`
        p-1 rounded hover:bg-muted/50 transition-colors
        focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring
        focus-visible:ring-offset-2
      `}
      aria-label={isSheetOpen ? "Close sidebar" : "Open sidebar"}
    >
      {isSheetOpen ? (
        <X className="h-4 w-4" />
      ) : (
        <Menu className="h-4 w-4" />
      )}
    </button>
  );
};