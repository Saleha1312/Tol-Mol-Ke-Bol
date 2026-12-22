import axios from 'axios';
import supabase from './supabase';

const API = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
});

// Send the logged-in user's Supabase access token; the backend requires it
// for /search, /verify-prices and the admin routes. getSession() refreshes it when needed.
API.interceptors.request.use(async (config) => {
    const { data } = await supabase.auth.getSession();
    const token = data?.session?.access_token;
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Session expired or missing: send the user to log in again.
API.interceptors.response.use(
    (res) => res,
    (error) => {
        if (error?.response?.status === 401 && !window.location.pathname.startsWith('/login')) {
            window.location.assign('/login?expired=1');
        }
        return Promise.reject(error);
    }
);

export default API;
