import * as React from "react";
import { cn } from "@/lib/utils";
import type { LucideIcon } from "lucide-react";

interface SidebarItemProps {
  icon: LucideIcon;
  label: string;
  active?: boolean;
  disabled?: boolean;
  href?: string;
  onClick?: () => void;
  title?: string;
}

export const SidebarItem = ({
  icon,
  label,
  active = false,
  disabled = false,
  href,
  onClick,
  title,
}: SidebarItemProps) => {
  const handleClick = (e: React.MouseEvent<HTMLAnchorElement | HTMLButtonElement>) => {
    if (disabled) {
      e.preventDefault();
      return;
    }
    onClick?.();
  };

  const Icon = icon;
  const baseClasses = "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors";
  const activeClasses = "bg-primary/10 text-primary";
  const inactiveClasses = "text-muted-foreground hover:bg-accent hover:text-accent-foreground";
  const disabledClasses = "opacity-50";

  // If href is provided, render as <a>, otherwise as <button>
  return href ? (
    <a
      href={href}
      onClick={handleClick}
      title={title}
      className={cn(
        baseClasses,
        active ? activeClasses : inactiveClasses,
        disabled ? disabledClasses : ""
      )}
    >
      <Icon className="h-4 w-4" />
      <span className="flex-1 truncate">{label}</span>
    </a>
  ) : (
    <button
      onClick={handleClick}
      disabled={disabled}
      title={title}
      className={cn(
        baseClasses,
        active ? activeClasses : inactiveClasses,
        disabled ? disabledClasses : ""
      )}
    >
      <Icon className="h-4 w-4" />
      <span className="flex-1 truncate">{label}</span>
    </button>
  );
};