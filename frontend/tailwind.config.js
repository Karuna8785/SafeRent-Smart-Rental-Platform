/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        'dark-green': '#12372A',
        'forest-green': '#436850',
        'sage-green': '#ADBC9F',
        cream: '#FBF7EF',
        gold: '#E9B44C',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        display: ['Plus Jakarta Sans', 'Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        card: '0 10px 30px -10px rgba(18, 55, 42, 0.10)',
      },
    },
  },
  plugins: [],
}
