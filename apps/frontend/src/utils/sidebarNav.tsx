import type { ReactNode } from "react";

import { API_DOCS_URL } from "../api/client";
import { ChaserFlowIcon, ChaserIcon, DocsIcon } from "./sidebarIcons";

export type NavItem = {
  label: string;
  to: string;
  icon: ReactNode;
  external?: boolean;
};

export const APP_NAV_ITEMS: NavItem[] = [
  { label: "Chaser", to: "/assistant", icon: <ChaserIcon /> },
];

export const ADMIN_SIDEBAR_NAV_ITEMS: NavItem[] = [
  {
    label: "Chaser flows",
    to: "/assistant/flows",
    icon: <ChaserFlowIcon />,
  },
];

export const SIDEBAR_NAV_ITEMS: NavItem[] = [
  ...APP_NAV_ITEMS,
  { label: "Docs", to: API_DOCS_URL, icon: <DocsIcon />, external: true },
];

export function isNavItemActive(pathname: string, item: NavItem): boolean {
  if (item.external) return false;
  if (item.to === "/") return pathname === "/";
  if (item.to === "/assistant") return pathname === "/assistant";
  return pathname === item.to || pathname.startsWith(`${item.to}/`);
}
