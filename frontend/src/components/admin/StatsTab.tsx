import { useEffect, useState } from "react";
import { getStats } from "../../services/adminApi";
import type { AdminStats } from "../../types/admin";
import { getErrorMessage } from "../../utils/errors";

const CARDS: { key: keyof AdminStats; label: string }[] = [
    { key: "users", label: "Users" },
    { key: "banned_users", label: "Banned users" },
    { key: "restaurants", label: "Restaurants" },
    { key: "reviews", label: "Reviews" },
    { key: "new_users_7d", label: "New users (7 days)" },
];

export default function StatsTab() {
    const [stats, setStats] = useState<AdminStats | null>(null);
    const [error, setError] = useState("");

    useEffect(() => {
        let cancelled = false;
        getStats()
            .then((data) => {
                if (!cancelled) setStats(data);
            })
            .catch((err) => {
                if (!cancelled) setError(getErrorMessage(err));
            });
        return () => {
            cancelled = true;
        };
    }, []);

    if (error) return <p className="rm-error">{error}</p>;
    if (stats === null) return <p className="rm-note">Loading...</p>;

    return (
        <div className="admin-stats">
            {CARDS.map((card) => (
                <div key={card.key} className="admin-stat">
                    <span className="admin-stat-number">{stats[card.key]}</span>
                    <span className="admin-stat-label">{card.label}</span>
                </div>
            ))}
        </div>
    );
}