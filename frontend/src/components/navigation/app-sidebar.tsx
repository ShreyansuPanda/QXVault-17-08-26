"use client";

import * as React from "react";
import { SidebarSection } from "./sidebar-section";
import { SidebarItem } from "./sidebar-item";
import { SidebarCollapseButton } from "./sidebar-collapse-button";
import { useSidebar } from "./sidebar-context";
import { navigationItems } from "@/constants/navigation";
import { groupNavigationBySection } from "@/lib/navigation";

export const AppSidebar = () => {
  const { isCollapsed, toggleCollapsed } = useSidebar();
  const brandingItem = navigationItems.find(item => item.id === "dashboard");
  const Icon = brandingItem?.icon;

  const widthClass = isCollapsed ? "w-[72px]" : "w-[256px]";
  const className = "flex-shrink-0 bg-background border-r border-border/50 flex flex-col h-screen " + widthClass + " transition-[width] duration-200 relative";

  return (
    <aside className={className}>
      {/* Collapse Button */}
      <SidebarCollapseButton isCollapsed={isCollapsed} onToggle={toggleCollapsed} />

      {/* Branding */}
      <div className="flex items-center gap-3 p-4">
        {Icon && <Icon className="h-5 w-5 text-primary" />}
        {!isCollapsed && (
          <div className="flex flex-col">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              QX Vault
            </span>
            <span className="text-sm font-medium text-foreground">
              Adaptive Cryptography Engine
            </span>
          </div>
        )}
      </div>
      <div className="h-px bg-border/50 my-4"></div>

      {/* Sections */}
      {groupNavigationBySection(navigationItems).map(({ section, items }) => (
        <SidebarSection title={section} isCollapsed={isCollapsed} key={section}>
          {items.map(item => (
            <SidebarItem
              key={item.id}
              icon={item.icon}
              label={item.label}
              active={item.id === "dashboard"}
              title={isCollapsed ? item.label : undefined}
              disabled={item.disabled ?? false}
              href={item.href}
            />
          ))}
        </SidebarSection>
      ))}

      {/* Footer */}
      <div className="mt-auto px-4 pt-4 pb-8 flex flex-col items-center gap-2 text-xs text-muted-foreground">
        {/* Workspace */}
        <div className="flex items-center gap-2">
          <span className="h-4 w-4 bg-muted/50 rounded flex items-center justify-center">
            <span className="text-xs font-semibold">WS</span>
          </span>
          <span>{!isCollapsed && "Workspace"}</span>
        </div>
        {/* Version */}
        <div className="flex items-center gap-2">
          <span className="h-4 w-4 bg-muted/50 rounded flex items-center justify-center">
            <span className="text-xs font-semibold">v</span>
          </span>
          <span>{!isCollapsed && "v3.0.0-alpha"}</span>
        </div>
      </div>
    </aside>
  );
}