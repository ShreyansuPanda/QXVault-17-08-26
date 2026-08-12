import * as React from "react"
import { cn } from "@/lib/utils"

const Card = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...props }, ref) => (
    <div
      ref={ref}
      className={cn(
        "rounded-xl border bg-card text-card-foreground shadow-sm transition-shadow hover:shadow-md",
        className
      )}
      {...props}
    />
  )
)
Card.displayName = "Card"

const CardHeader = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...props }, ref) => (
    <div ref={ref} className={cn("flex flex-col space-y-1.5 p-6", className)} {...props} />
  )
)
CardHeader.displayName = "CardHeader"

const CardTitle = React.forwardRef<HTMLParagraphElement, React.HTMLAttributes<HTMLHeadingElement>>(
  ({ className, ...props }, ref) => (
    <h3
      ref={ref}
      className={cn("text-xl font-semibold leading-none tracking-tight", className)}
      {...props}
    />
  )
)
CardTitle.displayName = "CardTitle"

const CardDescription = React.forwardRef<HTMLParagraphElement, React.HTMLAttributes<HTMLParagraphElement>>(
  ({ className, ...props }, ref) => (
    <p ref={ref} className={cn("text-sm text-muted-foreground", className)} {...props} />
  )
)
CardDescription.displayName = "CardDescription"

const CardContent = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...props }, ref) => (
    <div ref={ref} className={cn("p-6 pt-0", className)} {...props} />
  )
)
CardContent.displayName = "CardContent"

const CardFooter = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...props }, ref) => (
    <div ref={ref} className={cn("flex items-center p-6 pt-0", className)} {...props} />
  )
)
CardFooter.displayName = "CardFooter"

export interface MetricCardProps {
  title: string
  value: string | number
  description?: string
  trend?: { value: number; label: string; direction: "up" | "down" | "neutral" }
  icon?: React.ReactNode
  iconColor?: "primary" | "success" | "warning" | "destructive" | "info"
  className?: string
}

const iconColorClasses = {
  primary: "bg-primary/10 text-primary",
  success: "bg-green-500/10 text-green-500",
  warning: "bg-yellow-500/10 text-yellow-500",
  destructive: "bg-destructive/10 text-destructive",
  info: "bg-blue-500/10 text-blue-500",
} as const

export function MetricCard({
  title,
  value,
  description,
  trend,
  icon,
  iconColor = "primary",
  className,
}: MetricCardProps) {
  return (
    <Card className={cn("overflow-hidden", className)}>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
            {description && <CardDescription className="text-xs mt-1">{description}</CardDescription>}
          </div>
          {icon && (
            <div className={cn("p-2 rounded-lg", iconColorClasses[iconColor])}>
              {icon}
            </div>
          )}
        </div>
      </CardHeader>
      <CardContent className="pb-4">
        <div className="flex items-end justify-between">
          <div className="text-3xl font-bold tracking-tight">{value}</div>
          {trend && (
            <div
              className={cn(
                "flex items-center gap-1 text-sm font-medium",
                trend.direction === "up" && "text-green-600 dark:text-green-400",
                trend.direction === "down" && "text-red-600 dark:text-red-400",
                trend.direction === "neutral" && "text-muted-foreground"
              )}
            >
              {trend.direction === "up" && <span>↑</span>}
              {trend.direction === "down" && <span>↓</span>}
              {trend.direction === "neutral" && <span>→</span>}
              <span>{trend.value}%</span>
              <span className="text-muted-foreground">{trend.label}</span>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  )
}

export interface InformationCardProps {
  title: string
  children: React.ReactNode
  description?: string
  action?: React.ReactNode
  className?: string
}

export function InformationCard({ title, children, description, action, className }: InformationCardProps) {
  return (
    <Card className={className}>
      <CardHeader>
        <div className="flex items-start justify-between">
          <div>
            <CardTitle>{title}</CardTitle>
            {description && <CardDescription>{description}</CardDescription>}
          </div>
          {action}
        </div>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  )
}

export interface StatusCardProps {
  title: string
  status: "healthy" | "warning" | "critical" | "unknown"
  value?: string | number
  description?: string
  details?: React.ReactNode
  className?: string
}

const statusConfig = {
  healthy: { bg: "bg-green-500/10", text: "text-green-600 dark:text-green-400", label: "Healthy", icon: "●" },
  warning: { bg: "bg-yellow-500/10", text: "text-yellow-600 dark:text-yellow-400", label: "Warning", icon: "▲" },
  critical: { bg: "bg-red-500/10", text: "text-red-600 dark:text-red-400", label: "Critical", icon: "■" },
  unknown: { bg: "bg-gray-500/10", text: "text-gray-600 dark:text-gray-400", label: "Unknown", icon: "◆" },
} as const

export function StatusCard({ title, status, value, description, details, className }: StatusCardProps) {
  const config = statusConfig[status]
  return (
    <Card className={cn("border-l-4", config.bg, className)}>
      <CardContent className="pt-4">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2">
              <span className={cn("text-lg", config.text)}>{config.icon}</span>
              <CardTitle className="text-base">{title}</CardTitle>
            </div>
            {description && <CardDescription className="mt-1">{description}</CardDescription>}
            {value !== undefined && <div className="mt-2 text-2xl font-bold">{value}</div>}
          </div>
          <span
            className={cn(
              "px-2 py-1 text-xs font-medium rounded-full",
              config.bg,
              config.text
            )}
          >
            {config.label}
          </span>
        </div>
        {details && <div className="mt-4 pt-4 border-t">{details}</div>}
      </CardContent>
    </Card>
  )
}

export interface SectionCardProps {
  title: string
  description?: string
  children: React.ReactNode
  action?: React.ReactNode
  className?: string
}

export function SectionCard({ title, description, children, action, className }: SectionCardProps) {
  return (
    <Card className={className}>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>{title}</CardTitle>
            {description && <CardDescription>{description}</CardDescription>}
          </div>
          {action}
        </div>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  )
}

export interface GlassCardProps {
  children: React.ReactNode
  className?: string
  blur?: "sm" | "md" | "lg" | "xl"
  border?: boolean
}

const blurClasses = {
  sm: "backdrop-blur-sm",
  md: "backdrop-blur-md",
  lg: "backdrop-blur-lg",
  xl: "backdrop-blur-xl",
} as const

export function GlassCard({ children, className, blur = "md", border = true }: GlassCardProps) {
  return (
    <div
      className={cn(
        "rounded-xl bg-white/5 dark:bg-black/5",
        blurClasses[blur],
        border && "border border-white/10 dark:border-white/5",
        className
      )}
    >
      {children}
    </div>
  )
}

export { Card, CardHeader, CardFooter, CardTitle, CardDescription, CardContent }