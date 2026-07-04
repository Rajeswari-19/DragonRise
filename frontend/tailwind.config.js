/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ember: "#FF7A45",
        moss: "#5FA37A",
        amethyst: "#9B87C4",
        frost: "#6FB8D9",
        gold: "#E8B85C",
        void: "#0A0D17",
        panel: "#131A2B",
      },
      backdropBlur: {
        xs: "2px",
      },
    },
  },
  plugins: [],
};
