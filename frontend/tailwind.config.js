/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkest: "#0a0f1e",
        dark: "#0f172a",
        card: "#1e293b",
        cardhover: "#253449",
        input: "#0f172a",
        border: "#334155",
        borderfocus: "#06b6d4",
        emerald: {
          light: "#6ee7b7",
          DEFAULT: "#10b981",
          dark: "#047857"
        },
        gold: {
          light: "#fbdf62",
          DEFAULT: "#f59e0b",
          dark: "#b45309"
        },
        success: "#10b981",
        warning: "#f59e0b",
        danger: "#f43f5e",
        info: "#3b82f6",
      }
    },
  },
  plugins: [
    require("tailwindcss-animate")
  ],
}
