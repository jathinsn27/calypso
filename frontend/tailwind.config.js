/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
      animation: {
        'slide-in-right': 'slide-in-from-right 0.3s ease-out forwards',
        'slide-in-left': 'slide-in-from-left 0.3s ease-out forwards',
        'fade-in-scale-up': 'fade-in-scale-up 0.2s ease-out forwards',
      },
      keyframes: {
        'slide-in-from-right': {
          'from': {
            opacity: '0',
            transform: 'translateX(20px)',
          },
          'to': {
            opacity: '1',
            transform: 'translateX(0)',
          },
        },
        'slide-in-from-left': {
          'from': {
            opacity: '0',
            transform: 'translateX(-20px)',
          },
          'to': {
            opacity: '1',
            transform: 'translateX(0)',
          },
        },
        'fade-in-scale-up': {
          'from': {
            opacity: '0',
            transform: 'scale(0.95)',
          },
          'to': {
            opacity: '1',
            transform: 'scale(1)',
          },
        },
      },
      boxShadow: {
        'soft': '0 4px 6px -1px rgb(0 0 0 / 0.07), 0 2px 4px -2px rgb(0 0 0 / 0.07)',
      },
      spacing: {
        '4.5': '1.125rem',   // 18px - for precise alignment
        '5.5': '1.375rem',   // 22px
        '6.5': '1.625rem',   // 26px
        '15': '3.75rem',     // 60px
        '18': '4.5rem',      // 72px
      },
      fontSize: {
        'lg-precise': ['1.125rem', { lineHeight: '1.5rem', letterSpacing: '-0.01em' }], // 18px/24px
        'base-precise': ['1rem', { lineHeight: '1.375rem', letterSpacing: '-0.005em' }], // 16px/22px
        'sm-precise': ['0.875rem', { lineHeight: '1.25rem', letterSpacing: '0' }],       // 14px/20px
      },
    },
  },
  plugins: [],
}