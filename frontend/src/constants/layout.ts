export const LAYOUT = {
  sidebarWidth: 256, // pixels
  headerHeight: 64, // pixels
  contentPadding: 24, // pixels
} as const;

export type Layout = typeof LAYOUT;