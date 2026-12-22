import { createClient } from '@supabase/supabase-js';

// Public values: the anon / publishable key is meant to ship in the browser.
// Table access is blocked by Row Level Security; the frontend only uses Auth.
// vite.config.js fills these from VITE_* (local) or the NEXT_PUBLIC_* names
// the Supabase <-> Vercel integration syncs.
const supabase = createClient(
    import.meta.env.VITE_SUPABASE_URL,
    import.meta.env.VITE_SUPABASE_ANON_KEY
);

export default supabase;
