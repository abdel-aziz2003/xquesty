import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
// The tailwindcss() plugin (Tailwind v4) scans our JSX for utility classes and
// generates the CSS on the fly — no separate PostCSS or tailwind.config.js file.
export default defineConfig({
  plugins: [react(), tailwindcss()],
})
