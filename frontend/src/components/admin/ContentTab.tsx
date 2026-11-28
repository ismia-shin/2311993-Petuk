import { useEffect, useState } from "react";
import { getAdminReviews } from "../../services/adminApi";
import {
	deleteRestaurant,
	getRestaurants,
} from "../../services/restaurantApi";
import { deleteReview } from "../../services/reviewApi";
import type { AdminReview } from "../../types/admin";
import type { Restaurant } from "../../types/restaurant";
import { getErrorMessage } from "../../utils/errors";
import { formatRating } from "../../utils/ratings";

export default function ContentTab() {
	const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
	const [reviews, setReviews] = useState<AdminReview[]>([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState("");
	const [reloadKey, setReloadKey] = useState(0);

	useEffect(() => {
		let cancelled = false;
		Promise.all([getRestaurants(), getAdminReviews()])
			.then(([restaurantList, reviewList]) => {
				if (!cancelled) {
					setRestaurants(restaurantList);
					setReviews(reviewList);
				}
			})
			.catch((err) => {
				if (!cancelled) setError(getErrorMessage(err));
			})
			.finally(() => {
				if (!cancelled) setLoading(false);
			});
		return () => {
			cancelled = true;
		};
	}, [reloadKey]);

	// Run a delete, then reload both lists
	async function run(action: () => Promise<void>) {
		try {
			setError("");
			await action();
			setReloadKey((key) => key + 1);
		} catch (err) {
			setError(getErrorMessage(err));
		}
	}

	function handleDeleteRestaurant(restaurant: Restaurant) {
		if (
			!window.confirm(
				`Delete "${restaurant.name}" together with its menu and reviews?`,
			)
		) {
			return;
		}
		run(() => deleteRestaurant(restaurant.id));
	}

	function handleDeleteReview(review: AdminReview) {
		if (!window.confirm(`Delete the review by ${review.user_name}?`)) return;
		run(() => deleteReview(review.id));
	}

	if (loading) return <p className="rm-note">Loading...</p>;

	return (
		<div>
			{error && <p className="rm-error">{error}</p>}

			<h2 className="admin-section-title">
				Restaurants ({restaurants.length})
			</h2>
			{restaurants.length === 0 && <p className="rm-note">No restaurants.</p>}
			<ul className="admin-list">
				{restaurants.map((r) => (
					<li key={r.id} className="admin-list-item">
						<div className="admin-list-text">
							<strong>{r.name}</strong>
							<div className="admin-list-sub">
								{r.area} &middot; {r.cuisine} &middot;{" "}
								{r.owner_id === null ? "no owner" : `owner #${r.owner_id}`}
							</div>
						</div>
						<button
							type="button"
							className="btn btn-small btn-danger"
							onClick={() => handleDeleteRestaurant(r)}
						>
							Delete
						</button>
					</li>
				))}
			</ul>

			<h2 className="admin-section-title">Latest reviews</h2>
			{reviews.length === 0 && <p className="rm-note">No reviews.</p>}
			<ul className="admin-list">
				{reviews.map((review) => (
					<li key={review.id} className="admin-list-item">
						<div className="admin-list-text">
							<strong>{review.restaurant_name}</strong>
							<div className="admin-list-sub">
								by {review.user_name} &middot; &#9733;{" "}
								{formatRating(review.overall)}
							</div>
							{review.comment && <div>{review.comment}</div>}
						</div>
						<button
							type="button"
							className="btn btn-small btn-danger"
							onClick={() => handleDeleteReview(review)}
						>
							Delete
						</button>
					</li>
				))}
			</ul>
		</div>
	);
}