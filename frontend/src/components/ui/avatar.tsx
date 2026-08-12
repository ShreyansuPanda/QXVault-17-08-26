"use client"

import * as React from "react"
import * as AvatarPrimitives from "@radix-ui/react-avatar"
import { cn } from "@/lib/utils"

const Avatar = React.forwardRef<
  React.ElementRef<typeof AvatarPrimitives.Root>,
  React.ComponentPropsWithoutRef<typeof AvatarPrimitives.Root>
>(({ className, ...props }, ref) => (
  <AvatarPrimitives.Root
    ref={ref}
    className={cn("relative flex h-10 w-10 shrink-0 overflow-hidden rounded-full", className)}
    {...props}
  />
))
Avatar.displayName = AvatarPrimitives.Root.displayName

const AvatarImage = React.forwardRef<
  React.ElementRef<typeof AvatarPrimitives.Image>,
  React.ComponentPropsWithoutRef<typeof AvatarPrimitives.Image>
>(({ className, ...props }, ref) => (
  <AvatarPrimitives.Image
    ref={ref}
    className={cn("aspect-square h-full w-full object-cover", className)}
    {...props}
  />
))
AvatarImage.displayName = AvatarPrimitives.Image.displayName

const AvatarFallback = React.forwardRef<
  React.ElementRef<typeof AvatarPrimitives.Fallback>,
  React.ComponentPropsWithoutRef<typeof AvatarPrimitives.Fallback>
>(({ className, ...props }, ref) => (
  <AvatarPrimitives.Fallback
    ref={ref}
    className={cn(
      "flex h-full w-full items-center justify-center rounded-full bg-muted text-muted-foreground",
      className
    )}
    {...props}
  />
))
AvatarFallback.displayName = AvatarPrimitives.Fallback.displayName

interface AvatarProps {
  src?: string
  alt?: string
  fallback?: React.ReactNode
  size?: "sm" | "md" | "lg" | "xl" | "2xl"
  className?: string
}

const sizeClasses = {
  sm: "h-6 w-6 text-xs",
  md: "h-10 w-10 text-sm",
  lg: "h-12 w-12 text-base",
  xl: "h-16 w-16 text-lg",
  "2xl": "h-24 w-24 text-xl",
} as const

export function UserAvatar({ src, alt, fallback, size = "md", className }: AvatarProps) {
  return (
    <Avatar className={cn(sizeClasses[size], className)}>
      <AvatarImage src={src} alt={alt} />
      <AvatarFallback>
        {fallback || (alt ? alt.charAt(0).toUpperCase() : "?")}
      </AvatarFallback>
    </Avatar>
  )
}

export interface UserChipProps {
  name: string
  email?: string
  avatar?: string
  size?: "sm" | "md" | "lg"
  showEmail?: boolean
  className?: string
}

const chipSizeClasses = {
  sm: "gap-1.5 text-xs",
  md: "gap-2 text-sm",
  lg: "gap-2.5 text-base",
} as const

const avatarSizeMap = {
  sm: "sm" as const,
  md: "md" as const,
  lg: "lg" as const,
}

export function UserChip({ name, email, avatar, size = "md", showEmail = false, className }: UserChipProps) {
  const initials = name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .toUpperCase()
    .slice(0, 2)

  return (
    <div className={cn("flex items-center", chipSizeClasses[size], className)}>
      <UserAvatar src={avatar} alt={name} fallback={initials} size={avatarSizeMap[size]} />
      <div className="flex flex-col min-w-0">
        <span className="font-medium truncate">{name}</span>
        {showEmail && email && <span className="text-muted-foreground truncate">{email}</span>}
      </div>
    </div>
  )
}

export interface UserMenuProps {
  user: {
    name: string
    email: string
    avatar?: string
  }
  items: Array<{
    label: string
    icon?: React.ReactNode
    onClick: () => void
    variant?: "default" | "destructive"
    disabled?: boolean
  }>
  className?: string
}

export function UserMenu({ user, items, className }: UserMenuProps) {
  const [open, setOpen] = React.useState(false)

  return (
    <div className={cn("relative", className)} onMouseLeave={() => setOpen(false)} onBlur={() => setOpen(false)}>
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center gap-2 rounded-lg px-3 py-1.5 hover:bg-accent transition-colors"
        aria-expanded={open}
        aria-haspopup="menu"
      >
        <UserAvatar src={user.avatar} alt={user.name} size="sm" />
        <span className="hidden sm:block font-medium">{user.name}</span>
        <svg className="h-4 w-4 text-muted-foreground" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {open && (
        <div className="absolute right-0 mt-2 w-56 origin-top-right rounded-lg bg-popover border border-border shadow-lg animate-in fade-in-0 zoom-in-95 data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95">
          <div className="p-3 border-b">
            <UserAvatar src={user.avatar} alt={user.name} size="md" className="mr-3" />
            <div>
              <p className="font-medium truncate">{user.name}</p>
              <p className="text-xs text-muted-foreground truncate">{user.email}</p>
            </div>
          </div>
          <div className="py-1">
            {items.map((item, index) => (
              <button
                key={index}
                onClick={() => { item.onClick(); setOpen(false); }}
                disabled={item.disabled}
                className={cn(
                  "flex w-full items-center gap-2 rounded px-3 py-2 text-sm transition-colors",
                  "hover:bg-accent hover:text-accent-foreground",
                  item.disabled && "opacity-50 pointer-events-none",
                  item.variant === "destructive" && "text-destructive hover:bg-destructive/10"
                )}
              >
                {item.icon && <span className="h-4 w-4">{item.icon}</span>}
                {item.label}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export { Avatar, AvatarImage, AvatarFallback }