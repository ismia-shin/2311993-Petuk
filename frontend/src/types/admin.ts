import type { Role } from "./user";

export interface AdminUser {
    id: number;
    email: string;
    name: string;
    role: Role;
    is_banned: boolean;
    ban_reason: string | null;
    created_at: string;
}

export interface UserPage {
    items: AdminUser[];
    total: number;
    offset: number;
    limit: number;
}

export interface UserFilters {
    search: string;
    role: string;
    status: string;
}

export interface AdminStats {
    users: number;
    banned_users: number;
    restaurants: number;
    reviews: number;
    new_users_7d: number;
}

export interface AdminReview {
    id: number;
    restaurant_id: number;
    restaurant_name: string;
    user_id: number;
    user_name: string;
    overall: number;
    comment: string | null;
    created_at: string;
}

export interface AuditLog {
    id: number;
    user_id: number | null;
    email: string | null;
    action: string;
    detail: string | null;
    ip_address: string | null;
    user_agent: string | null;
    created_at: string;
}