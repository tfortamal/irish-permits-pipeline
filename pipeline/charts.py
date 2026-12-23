"""Two charts for the README, drawn from the gold tables.   python -m pipeline.charts"""

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pipeline.config import DATABASE, PROJECT_DIR  # noqa: E402

con = duckdb.connect(str(DATABASE), read_only=True)
docs = PROJECT_DIR / "docs"
docs.mkdir(exist_ok=True)

monthly = con.sql("SELECT month_start, permits FROM mart_monthly ORDER BY month_start").df()
fig, ax = plt.subplots(figsize=(10, 3.5))
ax.plot(monthly["month_start"], monthly["permits"], color="#2c6e9b")
ax.set_title("Employment permits issued per month, 2018-2026 (DETE company files)")
ax.set_ylabel("permits")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(docs / "monthly_permits.png", dpi=110)

top = con.sql("SELECT group_name, permits_latest_year FROM mart_top_sponsors LIMIT 15").df()[::-1]
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(top["group_name"], top["permits_latest_year"], color="#2c6e9b")
ax.set_title("Top 15 sponsoring employers, 2026 (January to November)")
ax.set_xlabel("permits")
fig.tight_layout()
fig.savefig(docs / "top_sponsors_2026.png", dpi=110)
print("charts saved in docs/")
