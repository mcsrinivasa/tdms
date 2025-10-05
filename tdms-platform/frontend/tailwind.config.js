/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        background: "#1a0d0d",
        card: "#2b0f0f",
        accent: "#b71c1c",
        accentLight: "#ef5350"
      }
    }
  },
  plugins: [],
};