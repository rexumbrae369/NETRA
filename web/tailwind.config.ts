import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        obsidian: "#070B14",
        panel: "#0E1525",
        verified: "#10B981",
        warn: "#F59E0B",
        danger: "#EF4444",
      },
    },
  },
  plugins: [],
};

export default config;
