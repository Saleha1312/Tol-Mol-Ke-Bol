import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // NEXT_PUBLIC_* lets the build read the public Supabase URL/key that the
  // Supabase <-> Vercel integration syncs. Only *public* values use these
  // prefixes; server secrets (e.g. SUPABASE_SERVICE_ROLE_KEY) are never exposed.
  envPrefix: ['VITE_', 'NEXT_PUBLIC_'],
})
