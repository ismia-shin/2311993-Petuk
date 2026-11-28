import { useState } from "react";
import ActivityTab from "../components/admin/ActivityTab";
import ContentTab from "../components/admin/ContentTab";
import StatsTab from "../components/admin/StatsTab";
import UsersTab from "../components/admin/UsersTab";
import "./AdminPage.css";

type Tab = "overview" | "users" | "content" | "activity";

const TABS: { id: Tab; label: string }[] = [
    { id: "overview", label: "Overview" },
    { id: "users", label: "Users" },
    { id: "content", label: "Content" },
    { id: "activity", label: "Activity" },
];

export default function AdminPage() {
    const [tab, setTab] = useState<Tab>("overview");

    return (
        <div className="admin">
            <h1>Admin dashboard</h1>
            <div className="admin-tabs" role="tablist">
                {TABS.map((item) => (
                    <button
                        key={item.id}
                        type="button"
                        role="tab"
                        aria-selected={tab === item.id}
                        className={`admin-tab ${tab === item.id ? "active" : ""}`}
                        onClick={() => setTab(item.id)}
                    >
                        {item.label}
                    </button>
                ))}
            </div>

            {tab === "overview" && <StatsTab />}
            {tab === "users" && <UsersTab />}
            {tab === "content" && <ContentTab />}
            {tab === "activity" && <ActivityTab />}
        </div>
    );
}