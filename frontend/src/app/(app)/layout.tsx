import * as React from "react";
import { AppShell } from "@/components/layout/app-shell";
import { SidebarProvider } from "@/components/navigation/sidebar-context";
import type { ReactNode } from "react";

export const metadata = {
  title: "QX Vault - Application",
};

export default function AppLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <SidebarProvider>
      <AppShell>{children}</AppShell>
    </SidebarProvider>
  );
}