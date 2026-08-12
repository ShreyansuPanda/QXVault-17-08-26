import * as React from "react";

export const SidebarFooter = () => {
  return (
    <div className="mt-auto px-4 pt-4 pb-8 text-xs text-muted-foreground">
      <div className="flex items-center gap-2 mb-2">
        <span className="h-4 w-4 bg-muted/50 rounded flex items-center justify-center">
          <span className="text-xs font-semibold">WS</span>
        </span>
        <span>Workspace</span>
      </div>
      <div className="flex items-center gap-2">
        <span className="h-4 w-4 bg-muted/50 rounded flex items-center justify-center">
          <span className="text-xs font-semibold">v</span>
        </span>
        <span>v3.0.0-alpha</span>
      </div>
    </div>
  );
};