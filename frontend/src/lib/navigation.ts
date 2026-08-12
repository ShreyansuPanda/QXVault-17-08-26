import type { NavigationItem } from "@/constants/navigation";

export function groupNavigationBySection(items: NavigationItem[]) {
  // Get unique sections preserving order of first appearance
  const sectionOrder: string[] = [];
  const seen = new Set<string>();
  for (const item of items) {
    if (!seen.has(item.section)) {
      seen.add(item.section);
      sectionOrder.push(item.section);
    }
  }
  return sectionOrder.map(section => ({
    section,
    items: items.filter(item => item.section === section),
  }));
}