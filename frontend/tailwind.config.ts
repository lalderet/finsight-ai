import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0b0f14",
        surface: "#121821",
        border: "#232b36",
        primary: "#3b82f6",
        muted: "#8b96a5",
      },
    },
  },
  plugins: [],
};

export default config;
