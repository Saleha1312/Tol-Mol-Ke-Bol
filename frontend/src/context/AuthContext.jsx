import { createContext, useContext, useState, useEffect } from 'react';
import supabase from '../supabase';

const AuthContext = createContext(null);

// Shape Supabase's user into what the app uses (user.name, user.email).
function toAppUser(user) {
    if (!user) return null;
    return {
        ...user,
        name: user.user_metadata?.name || user.email?.split('@')[0] || 'there',
    };
}

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        let cancelled = false;

        supabase.auth.getSession().then(({ data }) => {
            if (cancelled) return;
            setUser(toAppUser(data?.session?.user));
            setLoading(false);
        });

        // Keeps the user in sync across token refreshes, sign-outs and tabs.
        const { data: listener } = supabase.auth.onAuthStateChange((_event, session) => {
            setUser(toAppUser(session?.user));
        });

        return () => {
            cancelled = true;
            listener?.subscription?.unsubscribe();
        };
    }, []);

    const login = async (email, password) => {
        const { data, error } = await supabase.auth.signInWithPassword({ email, password });
        if (error) {
            throw error;
        }
        const appUser = toAppUser(data.user);
        setUser(appUser);
        return appUser;
    };

    const signup = async (name, email, password) => {
        const { data, error } = await supabase.auth.signUp({
            email,
            password,
            options: { data: { name } },
        });
        if (error) {
            throw error;
        }
        // Supabase hides whether an email is registered: for an existing
        // account it returns a user with no identities and no session.
        if (!data?.session && data?.user && (data.user.identities ?? []).length === 0) {
            throw new Error('An account with this email already exists. Please log in instead.');
        }
        // No session yet means Supabase emailed a confirmation code.
        if (data?.session) {
            setUser(toAppUser(data.user));
            return { user: data.user, requireEmailVerification: false };
        }
        return { user: data?.user ?? null, requireEmailVerification: true };
    };

    const verifyEmail = async (email, otp) => {
        const { data, error } = await supabase.auth.verifyOtp({ email, token: otp, type: 'signup' });
        if (error) {
            throw error;
        }
        const appUser = toAppUser(data.user);
        setUser(appUser);
        return appUser;
    };

    const logout = async () => {
        await supabase.auth.signOut();
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, loading, login, signup, verifyEmail, logout }}>
            {children}
        </AuthContext.Provider>
    );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}
