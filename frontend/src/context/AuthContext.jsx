import { createContext, useContext, useState, useEffect } from 'react';
import insforge from '../insforge';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        let cancelled = false;
        async function hydrateAuth() {
            const { data, error } = await insforge.auth.getCurrentUser();
            if (cancelled) return;
            setUser(error ? null : (data?.user ?? null));
            setLoading(false);
        }
        hydrateAuth();
        return () => {
            cancelled = true;
        };
    }, []);

    const login = async (email, password) => {
        const { data, error } = await insforge.auth.signInWithPassword({ email, password });
        if (error) {
            throw error;
        }
        setUser(data.user);
        return data.user;
    };

    const signup = async (name, email, password) => {
        const { data, error } = await insforge.auth.signUp({
            email,
            password,
            name
        });
        if (error) {
            throw error;
        }
        if (!data?.requireEmailVerification && data?.user) {
            setUser(data.user);
        }
        return data;
    };

    const verifyEmail = async (email, otp) => {
        const { data, error } = await insforge.auth.verifyEmail({ email, otp });
        if (error) {
            throw error;
        }
        setUser(data.user);
        return data.user;
    };

    const logout = async () => {
        await insforge.auth.signOut();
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
