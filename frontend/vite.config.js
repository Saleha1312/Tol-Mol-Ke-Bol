import { defineConfig, loadEnv } from 'vite'
import process from 'node:process'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // Load every variable (no prefix filter) only to pick out two public values.
  // The Supabase <-> Vercel integration syncs them as NEXT_PUBLIC_*, while
  // local development uses VITE_* in .env.local. Nothing else is exposed.
  const env = loadEnv(mode, process.cwd(), '')
  const supabaseUrl = env.VITE_SUPABASE_URL || env.NEXT_PUBLIC_SUPABASE_URL || env.SUPABASE_URL || ''
  const supabaseKey =
    env.VITE_SUPABASE_ANON_KEY ||
    env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY ||
    env.NEXT_PUBLIC_SUPABASE_ANON_KEY ||
    ''

  // Public keys only: never let a secret key be baked into the browser bundle.
  if (/^sb_secret_/.test(supabaseKey) || /service_role/.test(
    (() => { try { return atob(supabaseKey.split('.')[1] || '') } catch { return '' } })()
  )) {
    throw new Error('Refusing to build: the Supabase key for the frontend is a secret/service_role key.')
  }

  return {
    plugins: [react()],
    define: {
      'import.meta.env.VITE_SUPABASE_URL': JSON.stringify(supabaseUrl),
      'import.meta.env.VITE_SUPABASE_ANON_KEY': JSON.stringify(supabaseKey),
    },
  }
})
