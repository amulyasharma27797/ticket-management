export function InboxIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M4 6h16v12H4z" />
      <path d="M4 10h4l2 3h4l2-3h4" />
    </svg>
  );
}

export function ChartIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M4 20V10M10 20V4M16 20v-6M22 20H2" strokeLinecap="round" />
    </svg>
  );
}

export function TagIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M4 12V4h8l8 8-8 8-8-8z" />
      <circle cx="8" cy="8" r="1.5" fill="currentColor" stroke="none" />
    </svg>
  );
}

export function UsersIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <circle cx="9" cy="8" r="3" />
      <circle cx="17" cy="9" r="2.5" />
      <path d="M3 19c0-2.5 2.7-4.5 6-4.5s6 2 6 4.5M14 19c0-1.8 1.6-3.2 3.5-3.2" />
    </svg>
  );
}

export function SettingsIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <circle cx="12" cy="12" r="3" />
      <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </svg>
  );
}

export function ContactsIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <rect x="4" y="4" width="16" height="16" rx="2" />
      <circle cx="10" cy="10" r="2" />
      <path d="M6 18c0-2 1.8-3.5 4-3.5s4 1.5 4 3.5" />
    </svg>
  );
}

export function ChaserFlowIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path
        d="M12 4c-3.5 0-6 2.2-6 5.2 0 2.2 1.2 4.1 3.2 5.3-.3 1.5-1.1 2.8-2.2 3.5 1.4-.1 2.8-.8 3.8-1.8 1 .3 2 .5 3.2.5 3.5 0 6-2.2 6-5.2S15.5 4 12 4z"
        strokeLinejoin="round"
      />
      <circle cx="9.5" cy="10" r="0.9" fill="currentColor" stroke="none" />
      <circle cx="14.5" cy="10" r="0.9" fill="currentColor" stroke="none" />
    </svg>
  );
}

export function DocsIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M7 4h7l4 4v12H7z" />
      <path d="M14 4v4h4" />
      <path d="M10 12h6M10 16h6" />
    </svg>
  );
}

export function DashboardIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z" />
    </svg>
  );
}

type IconProps = {
  className?: string;
};

/** Chaser — spark catching up (motion trails + star) */
export function ChaserIcon({ className = "h-5 w-5" }: IconProps) {
  return (
    <svg
      viewBox="0 0 24 24"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      aria-hidden
    >
      <path
        d="M5 16.5c2.2-2.8 4.8-3.8 7.5-3.2 1.3.3 2.4 1 3.5 2.2"
        strokeLinecap="round"
        opacity="0.45"
      />
      <path
        d="M3.5 18.5c2.8-3.5 6-4.5 9.5-3.5"
        strokeLinecap="round"
        opacity="0.28"
      />
      <path
        d="M12 5.5l1.25 2.9 3.15 1.35-3.15 1.35L12 13.5l-1.25-2.9-3.15-1.35 3.15-1.35z"
        strokeLinejoin="round"
      />
      <circle cx="12" cy="9.5" r="0.85" fill="currentColor" stroke="none" />
    </svg>
  );
}

/** @deprecated Use ChaserIcon */
export function AssistantIcon() {
  return <ChaserIcon />;
}
