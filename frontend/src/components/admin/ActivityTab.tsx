import { useEffect, useState } from "react";
import { getActivity } from "../../services/adminApi";
import type { AuditLog } from "../../types/admin";
import { getErrorMessage } from "../../utils/errors";

const ACTION_LABELS: Record<string, string> = {
	login: "Login",
	login_failed: "Failed login",
	logout: "Logout",
	password_changed: "Password changed",
	role_changed: "Role changed",
	user_banned: "User banned",
	user_unbanned: "User unbanned",
};

function browserName(agent: string | null): string {
	if (!agent) return "-";
	if (agent.includes("Edg/")) return "Edge";
	if (agent.includes("Firefox/")) return "Firefox";
	if (agent.includes("Chrome/")) return "Chrome";
	if (agent.includes("Safari/")) return "Safari";
	return agent.slice(0, 30);
}

export default function ActivityTab() {
	const [entries, setEntries] = useState<AuditLog[] | null>(null);
	const [error, setError] = useState("");
	const [reloadKey, setReloadKey] = useState(0);

	useEffect(() => {
		let cancelled = false;
		getActivity()
			.then((data) => {
				if (!cancelled) {
					setEntries(data);
					setError("");
				}
			})
			.catch((err) => {
				if (!cancelled) setError(getErrorMessage(err));
			});
		return () => {
			cancelled = true;
		};
	}, [reloadKey]);

	if (entries === null) {
		return error ? (
			<p className="rm-error">{error}</p>
		) : (
			<p className="rm-note">Loading...</p>
		);
	}

	return (
		<div>
			<div className="admin-pager">
				<span>The last {entries.length} events, newest first</span>
				<button
					type="button"
					className="btn btn-small btn-ghost"
					onClick={() => setReloadKey((key) => key + 1)}
				>
					Refresh
				</button>
			</div>
			{error && <p className="rm-error">{error}</p>}
			{entries.length === 0 && <p className="rm-note">No events yet.</p>}
			{entries.length > 0 && (
				<div className="admin-table-wrap">
					<table className="admin-table">
						<thead>
							<tr>
								<th>When</th>
								<th>Event</th>
								<th>Who</th>
								<th>Detail</th>
								<th>IP address</th>
								<th>Browser</th>
							</tr>
						</thead>
						<tbody>
							{entries.map((entry) => (
								<tr
									key={entry.id}
									className={
										entry.action === "login_failed" ? "admin-row-warn" : ""
									}
								>
									<td>{new Date(entry.created_at).toLocaleString()}</td>
									<td>{ACTION_LABELS[entry.action] ?? entry.action}</td>
									<td>
										{entry.email ??
											(entry.user_id ? `#${entry.user_id}` : "unknown")}
									</td>
									<td>{entry.detail ?? "-"}</td>
									<td>{entry.ip_address ?? "-"}</td>
									<td title={entry.user_agent ?? ""}>
										{browserName(entry.user_agent)}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			)}
		</div>
	);
}