# ml_pipeline/recommend.py
# Rule-based recommendation engine: turns usage + transaction signals
# into plain-language feedback. Thresholds are heuristic, not learned.

# keyword found in pipeline name -> canonical name (matches synthetic_usage.csv)
ALIASES = [
    ("NETFLIX", "Netflix"),
    ("HOTSTAR", "Disney+ Hotstar"),
    ("CULT", "Gym Membership"),
    ("UDEMY", "Udemy"),
    ("SPOTIFY", "Spotify"),
    ("YOUTUBE", "YouTube Premium"),
    ("PRIME", "Amazon Prime"),
    ("ZOOM", "Zoom"),
    ("KINDLE", "Kindle Unlimited"),
    ("GOOGLE ONE", "Google One"),
]

CATEGORY_OVERRIDE = {
    "Netflix": "entertainment",
    "Spotify": "entertainment",
    "Disney+ Hotstar": "entertainment",
    "YouTube Premium": "entertainment",
    "Amazon Prime": "entertainment",
    "Gym Membership": "fitness",
    "Zoom": "saas",
    "Google One": "saas",
    "Kindle Unlimited": "news_education",
    "Udemy": "news_education",
}

# heuristic thresholds: hours/month below which a subscription is "underused"
MIN_HOURS = {
    "entertainment": 5,
    "saas": 3,
    "fitness": 4,
    "news_education": 2,
}


def canonical_name(display_name):
    """Map a messy pipeline name (e.g. 'NETFLIX COM') to a clean one ('Netflix')."""
    upper = display_name.upper()
    for keyword, canon in ALIASES:
        if keyword in upper:
            return canon
    return display_name  # unknown merchant: keep as is


def generate_feedback(name, category, monthly_cost, hours_last_30d=None,
                      price_increase_pct=0, overlap_count=0):
    """Return a list of feedback messages for one subscription."""
    msgs = []

    if hours_last_30d is not None:
        threshold = MIN_HOURS.get(category, 3)
        if hours_last_30d < threshold:
            cph = monthly_cost / max(hours_last_30d, 0.5)
            msgs.append(
                f"You used {name} for only {hours_last_30d:.1f} hrs in the last "
                f"30 days (≈ ₹{cph:,.0f} per hour). Consider cancelling "
                f"to save ₹{monthly_cost * 12:,.0f}/year."
            )
        else:
            msgs.append(f"{name} looks well used ({hours_last_30d:.1f} hrs this month).")

    if price_increase_pct >= 10:
        msgs.append(f"Price increased {price_increase_pct:.0f}% recently.")

    if overlap_count >= 2:
        msgs.append(
            f"You have {overlap_count} similar {category.replace('_', ' ')} "
            f"subscriptions. You may only need one."
        )

    return msgs