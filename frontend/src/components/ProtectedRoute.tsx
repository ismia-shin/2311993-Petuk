import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import type { Role } from "../types/user";

interface Props {
    children: ReactNode;
    roles?: Role[];
}

export default function ProtectedRoute({ children, roles }: Props) {
    const { user, loading } = useAuth();
    const location = useLocation();

    if (loading) {
        return <p className="rm-note">Loading...</p>;
    }
    if (!user) {
        return <Navigate to="/login" replace state={{ from: location.pathname }} />;
    }
    if (roles && !roles.includes(user.role)) {
        return <p className="rm-error">You do not have access to this page.</p>;
    }
    return <>{children}</>;
}