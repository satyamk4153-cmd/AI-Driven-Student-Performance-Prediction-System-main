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
        institutional: {
          50: "#f8fafc",
          100: "#f1f5f9",
          200: "#e2e8f0",
          300: "#cbd5e1",
          400: "#94a3b8",
          500: "#64748b",
          600: "#475569",
          700: "#334155",
          800: "#1e293b",
          900: "#0f172a",
          950: "#020617",
        },
        academic: {
          navy: "#0f172a",
          blue: "#1e3a8a",
          accent: "#2563eb",
          slate: "#334155"
        },
        risk: {
          high: {
            bg: "#fef2f2",
            border: "#fecaca",
            text: "#b91c1c",
            badge: "#dc2626"
          },
          medium: {
            bg: "#fffbeb",
            border: "#fde68a",
            text: "#b45309",
            badge: "#d97706"
          },
          low: {
            bg: "#ecfdf5",
            border: "#a7f3d0",
            text: "#047857",
            badge: "#059669"
          }
        }
      },
      fontFamily: {
        sans: [
          "Inter",
          "-apple-system",
          "BlinkMacSystemFont",
          '"Segoe UI"',
          "Roboto",
          '"Helvetica Neue"',
          "sans-serif"
        ]
      }
    },
  },
  plugins: [],
};
export default config;
