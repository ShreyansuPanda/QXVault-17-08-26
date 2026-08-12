import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors",
  {
    variants: {
      variant: {
        default: "bg-primary/10 text-primary border border-primary/20",
        secondary: "bg-secondary/50 text-secondary-foreground border border-secondary/30",
        destructive: "bg-destructive/10 text-destructive border border-destructive/20",
        outline: "bg-transparent text-foreground border border-input",
        success: "bg-green-500/10 text-green-600 dark:text-green-400 border border-green-500/20",
        warning: "bg-yellow-500/10 text-yellow-600 dark:text-yellow-400 border border-yellow-500/20",
        info: "bg-blue-500/10 text-blue-600 dark:text-blue-400 border border-blue-500/20",
        ghost: "bg-transparent text-muted-foreground hover:bg-accent",
      },
      size: {
        default: "px-2.5 py-0.5 text-xs",
        sm: "px-2 py-0.5 text-[10px]",
        lg: "px-3 py-1 text-sm",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
)

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {
  dot?: boolean
  dotColor?: string
}

function Badge({ className, variant, size, dot, dotColor, children, ...props }: BadgeProps) {
  return (
    <span
      className={cn(badgeVariants({ variant, size, className }))}
      {...props}
    >
      {dot && <span className={cn("w-1.5 h-1.5 rounded-full", dotColor)} />}
      {children}
    </span>
  )
}
Badge.displayName = "Badge"

export { Badge, badgeVariants }

export interface RiskBadgeProps {
  level: "critical" | "high" | "medium" | "low" | "info"
  label?: string
  showDot?: boolean
  size?: "sm" | "default" | "lg"
  className?: string
}

const riskConfig = {
  critical: { variant: "destructive" as const, label: "Critical", dotColor: "bg-red-500" },
  high: { variant: "destructive" as const, label: "High", dotColor: "bg-orange-500" },
  medium: { variant: "warning" as const, label: "Medium", dotColor: "bg-yellow-500" },
  low: { variant: "success" as const, label: "Low", dotColor: "bg-green-500" },
  info: { variant: "info" as const, label: "Info", dotColor: "bg-blue-500" },
} as const

export function RiskBadge({ level, label, showDot = true, size = "default", className }: RiskBadgeProps) {
  const config = riskConfig[level]
  return (
    <Badge
      variant={config.variant}
      size={size}
      dot={showDot}
      dotColor={config.dotColor}
      className={cn("capitalize", className)}
    >
      {label || config.label}
    </Badge>
  )
}

export interface CryptoBadgeProps {
  profile: "STANDARD_AES" | "HIGH_SECURITY_AES" | "HYBRID_AES_MLKEM" | "PQC_READY" | string
  showIcon?: boolean
  className?: string
}

const cryptoConfig: Record<string, { variant: "default" | "secondary" | "success" | "info"; label: string; icon: string }> = {
  STANDARD_AES: { variant: "default", label: "AES-256-GCM", icon: "🔐" },
  HIGH_SECURITY_AES: { variant: "secondary", label: "AES-256-GCM + Rotation", icon: "🔐🔄" },
  HYBRID_AES_MLKEM: { variant: "success", label: "AES-256-GCM + ML-KEM-768", icon: "🔐🛡️" },
  PQC_READY: { variant: "info", label: "PQC Ready", icon: "🛡️⚡" },
}

export function CryptoBadge({ profile, showIcon = true, className }: CryptoBadgeProps) {
  const config = cryptoConfig[profile] || { variant: "outline" as const, label: profile, icon: "❓" }
  return (
    <Badge variant={config.variant} className={cn("gap-1.5", className)}>
      {showIcon && <span aria-hidden="true">{config.icon}</span>}
      {config.label}
    </Badge>
  )
}

export interface PolicyBadgeProps {
  policy: string
  compliant: boolean
  className?: string
}

export function PolicyBadge({ policy, compliant, className }: PolicyBadgeProps) {
  return (
    <Badge
      variant={compliant ? "success" : "destructive"}
      dot={true}
      dotColor={compliant ? "bg-green-500" : "bg-red-500"}
      className={className}
    >
      {policy} {compliant ? "Compliant" : "Non-Compliant"}
    </Badge>
  )
}

export interface StatusBadgeProps {
  status: "active" | "inactive" | "pending" | "archived" | "draft" | "published"
  className?: string
}

const statusConfig: Record<string, { variant: "default" | "secondary" | "success" | "warning" | "destructive" | "info" | "ghost"; label: string }> = {
  active: { variant: "success", label: "Active" },
  inactive: { variant: "ghost", label: "Inactive" },
  pending: { variant: "warning", label: "Pending" },
  archived: { variant: "secondary", label: "Archived" },
  draft: { variant: "info", label: "Draft" },
  published: { variant: "default", label: "Published" },
}

export function StatusBadge({ status, className }: StatusBadgeProps) {
  const config = statusConfig[status] || { variant: "outline", label: status }
  return <Badge variant={config.variant} className={className}>{config.label}</Badge>
}

export interface ClassificationBadgeProps {
  classification: "api_key" | "token" | "password" | "certificate" | "private_key" | "generic" | string
  className?: string
}

const classificationConfig: Record<string, { variant: "default" | "secondary" | "success" | "warning" | "info" | "destructive"; label: string; icon: string }> = {
  api_key: { variant: "destructive", label: "API Key", icon: "🔑" },
  token: { variant: "warning", label: "Token", icon: "🎫" },
  password: { variant: "destructive", label: "Password", icon: "🔒" },
  certificate: { variant: "info", label: "Certificate", icon: "📜" },
  private_key: { variant: "destructive", label: "Private Key", icon: "🗝️" },
  generic: { variant: "secondary", label: "Generic", icon: "📦" },
}

export function ClassificationBadge({ classification, className }: ClassificationBadgeProps) {
  const config = classificationConfig[classification] || { variant: "outline", label: classification, icon: "❓" }
  return (
    <Badge variant={config.variant} className={cn("gap-1.5", className)}>
      <span aria-hidden="true">{config.icon}</span>
      {config.label}
    </Badge>
  )
}