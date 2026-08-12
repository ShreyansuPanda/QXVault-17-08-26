import * as React from "react"
import { cn } from "@/lib/utils"
import { AlertCircle, CheckCircle, Info, XCircle, AlertTriangle } from "lucide-react"

const alertVariants = {
  default: "bg-background border-border",
  destructive: "bg-destructive/10 border-destructive/50 text-destructive",
  success: "bg-green-500/10 border-green-500/50 text-green-700 dark:text-green-400",
  warning: "bg-yellow-500/10 border-yellow-500/50 text-yellow-700 dark:text-yellow-400",
  info: "bg-blue-500/10 border-blue-500/50 text-blue-700 dark:text-blue-400",
} as const

const iconMap = {
  default: AlertCircle,
  destructive: AlertCircle,
  success: CheckCircle,
  warning: AlertTriangle,
  info: Info,
} as const

export interface AlertProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: keyof typeof alertVariants
  title?: string
  description?: string
  dismissible?: boolean
  onDismiss?: () => void
}

export function Alert({
  className,
  variant = "default",
  title,
  description,
  dismissible = false,
  onDismiss,
  children,
  ...props
}: AlertProps) {
  const Icon = iconMap[variant]

  return (
    <div
      role="alert"
      className={cn(
        "relative w-full rounded-lg border p-4 [&>svg]:absolute [&>svg]:left-4 [&>svg]:top-4 [&>svg]:text-current [&>svg]:h-5 [&>svg]:w-5",
        alertVariants[variant],
        dismissible && "pr-10",
        className
      )}
      {...props}
    >
      <Icon className="shrink-0" />
      <div className="ml-6 grid gap-1">
        {title && <h5 className="text-sm font-medium">{title}</h5>}
        {description && <div className="text-sm opacity-90">{description}</div>}
        {children && <div className="text-sm">{children}</div>}
      </div>
      {dismissible && (
        <button
          onClick={onDismiss}
          className={cn(
            "absolute right-3 top-3 rounded-md p-1 text-foreground/50 hover:text-foreground focus:outline-none focus:ring-2 focus:ring-ring",
            variant === "destructive" && "hover:text-destructive"
          )}
          aria-label="Dismiss"
        >
          <XCircle className="h-4 w-4" />
        </button>
      )}
    </div>
  )
}