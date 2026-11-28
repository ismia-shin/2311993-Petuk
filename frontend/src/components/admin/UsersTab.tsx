import { useEffect, useState } from "react";
import type { SyntheticEvent } from "react";
import { useAuth } from "../../hooks/useAuth";
import { changeRole, getUsers, setBan } from "../../services/adminApi";
import type { AdminUser, UserFilters, UserPage } from "../../types/admin";
import type { Role } from "../../types/user";
import { getErrorMessage } from "../../utils/errors";

const PAGE_SIZE = 10;
const ROLES: Role[] = ["customer", "owner", "admin"];

export default function UsersTab() {
	const { user: me } = useAuth();
	const [searchInput, setSearchInput] = useState("");
	const [filters, setFilters] = useState<UserFilters>({
		search: "",
		role: "",
		status: "",
	});
	const [offset, setOffset] = useState(0);
	const [page, setPage] = useState<UserPage | null>(null);
	const [error, setError] = useState("");
	const [reloadKey, setReloadKey] = useState(0);

	useEffect(() => {
		let cancelled = false;
		getUsers(filters, offset, PAGE_SIZE)
			.then((data) => {
				if (!cancelled) {
					setPage(data);
					setError("");
				}
			})
			.catch((err) => {
				if (!cancelled) setError(getErrorMessage(err));
			});
		return () => {
			cancelled = true;
		};
	}, [filters, offset, reloadKey]);

	function handleSearch(event: SyntheticEvent) {
		event.preventDefault();
		setOffset(0);
		setFilters({ ...filters, search: searchInput.trim() });
	}

	function handleFilter(name: "role" | "status", value: string) {
		setOffset(0);
		setFilters({ ...filters, [name]: value });
	}

	async function run(action: () => Promise<unknown>) {
		try {
			setError("");
			await action();
			setReloadKey((key) => key + 1);
		} catch (err) {
			setError(getErrorMessage(err));
		}
	}

	function handleRoleChange(target: AdminUser, role: Role) {
		if (role === target.role) return;
		if (
			!window.confirm(`Change ${target.name} from ${target.role} to ${role}?`)
		) {
			return;
		}
		run(() => changeRole(target.id, role));
	}

	function handleBan(target: AdminUser) {
		const reason = window.prompt(`Why are you banning ${target.email}?`);
		if (!reason || !reason.trim()) return;
		run(() => setBan(target.id, true, reason.trim()));
	}

	function handleUnban(target: AdminUser) {
		run(() => setBan(target.id, false));
	}

	if (page === null) {
		return error ? (
			<p className="rm-error">{error}</p>
		) : (
			<p className="rm-note">Loading...</p>
		);
	}

	const first = page.total === 0 ? 0 : page.offset + 1;
	const last = Math.min(page.offset + page.limit, page.total);

	return (
		<div>
			<form className="admin-filters" onSubmit={handleSearch}>
				<input
					aria-label="Search users"
					placeholder="Search by name or email"
					value={searchInput}
					maxLength={100}
					onChange={(e) => setSearchInput(e.target.value)}
				/>
				<select
					aria-label="Filter by role"
					value={filters.role}
					onChange={(e) => handleFilter("role", e.target.value)}
				>
					<option value="">All roles</option>
					{ROLES.map((role) => (
						<option key={role} value={role}>
							{role}
						</option>
					))}
				</select>
				<select
					aria-label="Filter by status"
					value={filters.status}
					onChange={(e) => handleFilter("status", e.target.value)}
				>
					<option value="">All statuses</option>
					<option value="active">Active</option>
					<option value="banned">Banned</option>
				</select>
				<button type="submit" className="btn btn-primary btn-small">
					Search
				</button>
			</form>

			{error && <p className="rm-error">{error}</p>}
			{page.items.length === 0 && <p className="rm-note">No users found.</p>}

			{page.items.length > 0 && (
				<div className="admin-table-wrap">
					<table className="admin-table">
						<thead>
							<tr>
								<th>Name</th>
								<th>Email</th>
								<th>Role</th>
								<th>Status</th>
								<th>Actions</th>
							</tr>
						</thead>
						<tbody>
							{page.items.map((u) => {
								const isMe = me !== null && u.id === me.id;
								return (
									<tr key={u.id}>
										<td>
											{u.name}
											{isMe ? " (you)" : ""}
										</td>
										<td>{u.email}</td>
										<td>
											<select
												aria-label={`Role of ${u.email}`}
												value={u.role}
												disabled={isMe}
												onChange={(e) =>
													handleRoleChange(u, e.target.value as Role)
												}
											>
												{ROLES.map((role) => (
													<option key={role} value={role}>
														{role}
													</option>
												))}
											</select>
										</td>
										<td>
											{u.is_banned ? (
												<>
													<span className="status-badge banned">Banned</span>
													{u.ban_reason && (
														<div className="admin-reason">{u.ban_reason}</div>
													)}
												</>
											) : (
												<span className="status-badge active">Active</span>
											)}
										</td>
										<td>
											{u.is_banned && (
												<button
													type="button"
													className="btn btn-small btn-soft"
													onClick={() => handleUnban(u)}
												>
													Unban
												</button>
											)}
											{!u.is_banned && !isMe && u.role !== "admin" && (
												<button
													type="button"
													className="btn btn-small btn-danger"
													onClick={() => handleBan(u)}
												>
													Ban
												</button>
											)}
										</td>
									</tr>
								);
							})}
						</tbody>
					</table>
				</div>
			)}

			<div className="admin-pager">
				<span>
					Showing {first}-{last} of {page.total}
				</span>
				<div className="rm-row">
					<button
						type="button"
						className="btn btn-small btn-ghost"
						disabled={offset === 0}
						onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
					>
						Previous
					</button>
					<button
						type="button"
						className="btn btn-small btn-ghost"
						disabled={offset + PAGE_SIZE >= page.total}
						onClick={() => setOffset(offset + PAGE_SIZE)}
					>
						Next
					</button>
				</div>
			</div>
		</div>
	);
}