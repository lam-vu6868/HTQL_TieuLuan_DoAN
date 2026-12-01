const token = (n) => `rgb(var(--${n}) / <alpha-value>)`;

/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        bg: token("bg"),
        surface: token("surface"),
        border: token("border"),
        fg: token("fg"),
        muted: token("muted"),
        primary: token("primary"),
        "primary-hover": token("primary-hover"),
        success: token("success"),
        warning: token("warning"),
        danger: token("danger"),
        info: token("info"),
      },
      fontFamily: { sans: ['"Inter Variable"', "system-ui", "sans-serif"] },
    },
  },
  plugins: [],
};
