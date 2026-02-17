/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        border: "hsl(214 32% 91%)",
        input: "hsl(214 32% 91%)",
        ring: "hsl(207 100% 45%)",
        background: "hsl(210 33% 98%)",
        foreground: "hsl(215 27% 14%)",
        card: "hsl(0 0% 100%)",
        primary: "hsl(207 100% 45%)",
        "primary-foreground": "hsl(210 40% 98%)",
        muted: "hsl(214 32% 96%)",
        "muted-foreground": "hsl(215 16% 42%)",
        danger: "hsl(0 74% 42%)",
        success: "hsl(146 65% 35%)",
        warning: "hsl(35 92% 45%)"
      },
      borderRadius: {
        lg: "0.8rem",
        md: "0.6rem",
        sm: "0.4rem"
      },
      boxShadow: {
        soft: "0 12px 30px rgba(11, 35, 75, 0.08)"
      }
    }
  },
  plugins: []
};
