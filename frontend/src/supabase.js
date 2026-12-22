import { createClient } from '@supabase/supabase-js';

// Public values: the anon / publishable key is meant to ship in the browser.
// Table access is blocked by Row Level Security; the frontend only uses Auth.
// vite.config.js fills these from VITE_* (local) or the NEXT_PUBLIC_* names
// the Supabase <-> Vercel integration syncs.
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

export const authConfigured = Boolean(
    supabaseUrl && /^https?:\/\//.test(supabaseUrl) && supabaseKey
);

const notConfigured = { message: 'Login is temporarily unavailable. Please try again later.' };

// If the build is missing its Supabase settings, keep the rest of the site
// (search, Buy Now) working and make only the auth calls fail politely.
const authStub = {
    getSession: async () => ({ data: { session: null }, error: null }),
    onAuthStateChange: () => ({ data: { subscription: { unsubscribe() {} } } }),
    signInWithPassword: async () => ({ data: {}, error: notConfigured }),
    signUp: async () => ({ data: {}, error: notConfigured }),
    verifyOtp: async () => ({ data: {}, error: notConfigured }),
    signOut: async () => ({ error: null }),
};

if (!authConfigured) {
    console.error('Supabase URL/key missing from this build: login and signup are disabled.');
}

const supabase = authConfigured ? createClient(supabaseUrl, supabaseKey) : { auth: authStub };

export default supabase;
