import * as React from "react"
import { cn } from "@/lib/utils"

interface SidebarItemProps {
  label: string
  href?: string
  icon?: React.ReactNode
  badge?: string | number
  badgeVariant?: "default" | "destructive" | "success" | "warning" | "info"
  active?: boolean
  disabled?: boolean
  onClick?: () => void
  className?: string
  children?: React.ReactNode
  level?: number
}

const badgeVariants = {
  default: "bg-muted text-muted-foreground",
  destructive: "bg-destructive/10 text-destructive",
  success: "bg-green-500/10 text-green-600 dark:text-green-400",
  warning: "bg-yellow-500/10 text-yellow-600 dark:text-yellow-400",
  info: "bg-blue-500/10 text-blue-600 dark:text-blue-400",
} as const

export function SidebarItem({
  label,
  href,
  icon,
  badge,
  badgeVariant = "default",
  active = false,
  disabled = false,
  onClick,
  className,
  children,
  level = 0,
}: SidebarItemProps) {
  const baseClasses = "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
  const activeClasses = "bg-primary/10 text-primary"
  const inactiveClasses = "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
  const disabledClasses = "opacity-50 pointer-events-none"

  const content = (
    <>
      {icon && <span className="flex-shrink-0 h-5 w-5" aria-hidden="true">{icon}</span>}
      <span className="flex-1 truncate">{label}</span>
      {badge && (
        <span className={cn("flex-shrink-0 px-2 py-0.5 text-xs font-medium rounded-full", badgeVariants[badgeVariant])}>
          {badge}
        </span>
      )}
      {children && <span className="ml-auto">{children}</span>}
    </>
  )

  if (href) {
    return (
      <a
        href={href}
        className={cn(baseClasses, active ? activeClasses : inactiveClasses, disabled && disabledClasses, `pl-${4 + level}`, className)}
        aria-current={active ? "page" : undefined}
        tabIndex={disabled ? -1 : undefined}
        onClick={(e) => { if (disabled) e.preventDefault(); onClick?.() }}
      >
        {content}
      </a>
    )
  }

  return (
    <button
      type="button"
      className={cn(baseClasses, active ? activeClasses : inactiveClasses, disabled && disabledClasses, `pl-${4 + level}`, className)}
      onClick={onClick}
      disabled={disabled}
      aria-expanded={children ? true : undefined}
    >
      {content}
    </button>
  )
}

export interface NavigationGroupProps {
  label?: string
  children: React.ReactNode
  className?: string
}

export function NavigationGroup({ label, children, className }: NavigationGroupProps) {
  return (
    <div className={cn("space-y-1", className)}>
      {label && (
        <p className="px-3 py-1 text-xs font-semibold text-muted-foreground uppercase tracking-wider">
          {label}
        </p>
      )}
      <div className="space-y-0.5">{children}</div>
    </div>
  )
}