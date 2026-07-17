/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        bg: {
          deep: "#0A0C10",
          panel: "#12161C",
          raised: "#171C24",
        },
        line: "#262C36",
        ink: {
          DEFAULT: "#E4E8ED",
          muted: "#7C8797",
          faint: "#4A5261",
        },
        long: "#33D17A",
        short: "#FF5C5C",
        signal: "#F0A500",
        info: "#4FD1E8",
      },
      fontFamily: {
        mono: ["'JetBrains Mono'", "ui-monospace", "SFMono-Regular", "monospace"],
        sans: ["'Inter'", "ui-sans-serif", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};


