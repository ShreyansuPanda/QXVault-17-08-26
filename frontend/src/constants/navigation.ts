import type { LucideIcon } from "lucide-react";
import { ShieldCheck, Shield, KeyRound, ClipboardList, FileClock, BarChart3, Users, Key, PlugZap, Settings, BookOpen, CircleHelp } from "lucide-react";

export interface NavigationItem {
  id: string;
  label: string;
  icon: LucideIcon;
  href: string;
  section: string;
  disabled?: boolean;
  badge?: string;
}

export const navigationItems: NavigationItem[] = [
  // MAIN section
  {
    id: "dashboard",
    label: "Dashboard",
    icon: ShieldCheck,
    href: "/dashboard",
    section: "MAIN",
  },
  {
    id: "vault",
    label: "Vault",
    icon: Shield,
    href: "/vault",
    section: "MAIN",
  },
  {
    id: "secrets",
    label: "Secrets",
    icon: KeyRound,
    href: "/secrets",
    section: "MAIN",
  },
  {
    id: "policies",
    label: "Policies",
    icon: ClipboardList,
    href: "/policies",
    section: "MAIN",
  },
  {
    id: "audit-logs",
    label: "Audit Logs",
    icon: FileClock,
    href: "/audit-logs",
    section: "MAIN",
  },
  {
    id: "analytics",
    label: "Analytics",
    icon: BarChart3,
    href: "/analytics",
    section: "MAIN",
  },
  // MANAGEMENT section
  {
    id: "users",
    label: "Users",
    icon: Users,
    href: "/users",
    section: "MANAGEMENT",
  },
  {
    id: "api-keys",
    label: "API Keys",
    icon: Key,
    href: "/api-keys",
    section: "MANAGEMENT",
  },
  {
    id: "integrations",
    label: "Integrations",
    icon: PlugZap,
    href: "/integrations",
    section: "MANAGEMENT",
  },
  // SYSTEM section
  {
    id: "settings",
    label: "Settings",
    icon: Settings,
    href: "/settings",
    section: "SYSTEM",
  },
  {
    id: "documentation",
    label: "Documentation",
    icon: BookOpen,
    href: "/documentation",
    section: "SYSTEM",
  },
  {
    id: "help-center",
    label: "Help Center",
    icon: CircleHelp,
    href: "/help",
    section: "SYSTEM",
  },
];