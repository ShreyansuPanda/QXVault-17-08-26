"use client";

import * as React from "react";
import { SidebarMobileTrigger } from "@/components/navigation/sidebar-mobile-trigger";
import { TopbarPlaceholder } from "./topbar-placeholder";
import { useSidebar } from "@/components/navigation/sidebar-context";
import { AppSidebar } from "@/components/navigation/app-sidebar";
import { Sheet, SheetTrigger, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";

export const TopBar = () => {
  const { isMobileOpen, toggleMobile } = useSidebar();

  // Close sheet on ESC key when open
  React.useEffect(() => {
    if (!isMobileOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        toggleMobile();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isMobileOpen, toggleMobile]);

  return (
    <div className="flex w-full items-center justify-between">
      {/* Mobile Trigger - hidden on desktop */}
      <div className="block md:hidden">
        <Sheet open={isMobileOpen}>
          <SheetTrigger asChild>
            <SidebarMobileTrigger isSheetOpen={isMobileOpen} toggle={toggleMobile} />
          </SheetTrigger>
          <SheetContent className="w-64">
            <SheetHeader className="pb-4">
              <SheetTitle className="text-lg font-semibold">Sidebar</SheetTitle>
            </SheetHeader>
            <AppSidebar />
          </SheetContent>
        </Sheet>
      </div>
      {/* Desktop Placeholder - hidden on mobile */}
      <div className="hidden md:block">
        <TopbarPlaceholder />
      </div>
    </div>
  );
};