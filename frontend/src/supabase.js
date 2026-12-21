import { createClient } from '@supabase/supabase-js';

// Public values: the anon / publishable key is meant to ship in the browser.
// Table access is blocked by Row Level Security; the frontend only uses Auth.
// VITE_* is set by hand (local .env.local); NEXT_PUBLIC_* is synced to Vercel
// by the Supabase integration.
const env = import.meta.env;
const supabaseUrl = env.VITE_SUPABASE_URL || env.NEXT_PUBLIC_SUPABASE_URL;
const supabaseKey =
    env.VITE_SUPABASE_ANON_KEY ||
    env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY ||
    env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

const supabase = createClient(supabaseUrl, supabaseKey);

export default supabase;
