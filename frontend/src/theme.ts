/** CodeVerity AI: independent indigo and midnight-navy visual identity. */
export const theme = {
  colors: {
    primary: { DEFAULT: "#4F46E5", container: "#6366F1", dark: "#3730A3", soft: "#E0E7FF", tint: "#EEF2FF" },
    page: "#F4F5FA",
    card: "#FFFFFF",
    cardAlt: "#F8F9FC",
    line: "#DCE2EE",
    ink: "#1E293B",
    body: "#334155",
    muted: "#64748B",
    ok: { DEFAULT: "#0F766E", soft: "#DCF3EE", line: "#A7DDD2" },
    warn: { DEFAULT: "#9A5B00", soft: "#FFF1DA", line: "#F2CF94" },
    bad: { DEFAULT: "#BA1A1A", soft: "#FFE9E6", line: "#F3B5AE" },
    info: { DEFAULT: "#12629D", soft: "#E3F0FB", line: "#B5D4EE" },
  },
  fonts: {
    headline: ['"Plus Jakarta Sans"', "system-ui", "sans-serif"],
    sans: ['"Manrope"', "system-ui", "sans-serif"],
    mono: ['"JetBrains Mono"', "ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
  },
  radius: { card: "1.5rem", panel: "1.25rem", pill: "9999px" },
  shadow: {
    soft: "0 1px 2px rgba(15,23,42,.04), 0 8px 24px -12px rgba(15,23,42,.10)",
    lift: "0 2px 4px rgba(15,23,42,.05), 0 18px 40px -16px rgba(79,70,229,.22)",
  },
} as const;

export const TRIAGE_STYLE = {
  AUTO_APPROVE: { label: "Auto-approve", cls: "bg-ok-soft text-ok border-ok-line", dot: "bg-ok" },
  NEEDS_MENTOR: { label: "Needs mentor", cls: "bg-warn-soft text-warn border-warn-line", dot: "bg-warn" },
  BLOCKER: { label: "Blocker", cls: "bg-bad-soft text-bad border-bad-line", dot: "bg-bad" },
} as const;

export const SEVERITY_STYLE = {
  critical: "bg-bad-soft text-bad border-bad-line",
  warning: "bg-warn-soft text-warn border-warn-line",
  info: "bg-info-soft text-info border-info-line",
} as const;
