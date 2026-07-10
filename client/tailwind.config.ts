import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          bg:           "var(--bg)",
          surface:      "var(--surface)",
          card:         "var(--card)",
          border:       "var(--border)",
          gold:         "var(--gold)",
          "gold-light": "var(--gold-light)",
          "gold-dim":   "var(--gold-dim)",
          "gold-bg":    "var(--gold-bg)",
          "gold-border":"var(--gold-border)",
          "text-primary":   "var(--text-primary)",
          "text-secondary": "var(--text-secondary)",
          "text-muted":     "var(--text-muted)",
          green:   "var(--positive)",
          red:     "var(--negative)",
          "red-bg":"var(--negative-bg)",
          teal:         "var(--accent-teal)",
          "teal-bg":    "var(--accent-teal-bg)",
          violet:       "var(--accent-violet)",
          "violet-bg":  "var(--accent-violet-bg)",
          "violet-border": "var(--accent-violet-border)",
          sky:          "var(--accent-sky)",
          "sky-bg":     "var(--accent-sky-bg)",
          coral:        "var(--accent-coral)",
          "coral-bg":   "var(--accent-coral-bg)",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "serif"],
        body:    ["var(--font-body)",    "sans-serif"],
        mono:    ["var(--font-mono)",    "monospace"],
      },
      backgroundImage: {
        "gold-gradient": "linear-gradient(135deg, var(--gold) 0%, var(--gold-light) 50%, var(--gold) 100%)",
      },
      animation: {
        "fade-up":    "fadeUp 0.45s ease forwards",
        "pulse-gold": "pulseGold 2s ease-in-out infinite",
      },
      keyframes: {
        fadeUp: {
          "0%":   { opacity: "0", transform: "translateY(14px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        pulseGold: {
          "0%, 100%": { boxShadow: "0 0 0 0 rgba(201,168,76,0)" },
          "50%":      { boxShadow: "0 0 0 8px rgba(201,168,76,0.15)" },
        },
      },
    },
  },
  plugins: [],
};
export default config;
