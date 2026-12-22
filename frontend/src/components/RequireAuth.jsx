import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

// Pages wrapped in this are for signed-in users only; everyone else is sent
// to Sign Up first (with a link to Log in there).
export default function RequireAuth({ children }) {
    const { user, loading } = useAuth();
    const location = useLocation();

    if (loading) {
        return <div className="auth-loading" style={{ padding: '4rem', textAlign: 'center' }}>Loading…</div>;
    }
    if (!user) {
        return <Navigate to="/signup" replace state={{ from: location.pathname }} />;
    }
    return children;
}
