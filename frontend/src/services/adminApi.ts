import type {
    AdminReview,
    AdminStats,
    AdminUser,
    AuditLog,
    UserFilters,
    UserPage,
} from "../types/admin";
import type { Role } from "../types/user";
import { request } from "./api";

const ADMIN_URL = "/api/v1/admin";

export function getStats(): Promise<AdminStats> {
    return request<AdminStats>(`${ADMIN_URL}/stats`);
}

export function getUsers(
    filters: UserFilters,
    offset: number,
    limit: number,
): Promise<UserPage> {
    const params = new URLSearchParams({
        offset: String(offset),
        limit: String(limit),
    });
    if (filters.search) params.set("search", filters.search);
    if (filters.role) params.set("role", filters.role);
    if (filters.status) params.set("status", filters.status);
    return request<UserPage>(`${ADMIN_URL}/users?${params.toString()}`);
}

export function changeRole(id: number, role: Role): Promise<AdminUser> {
    return request<AdminUser>(`${ADMIN_URL}/users/${id}/role`, {
        method: "PUT",
        body: JSON.stringify({ role }),
    });
}

export function setBan(
    id: number,
    banned: boolean,
    reason?: string,
): Promise<AdminUser> {
    return request<AdminUser>(`${ADMIN_URL}/users/${id}/ban`, {
        method: "PUT",
        body: JSON.stringify({ banned, reason: reason ?? null }),
    });
}

export function getAdminReviews(): Promise<AdminReview[]> {
    return request<AdminReview[]>(`${ADMIN_URL}/reviews?limit=50`);
}

export function getActivity(): Promise<AuditLog[]> {
    return request<AuditLog[]>(`${ADMIN_URL}/activity?limit=50`);
}