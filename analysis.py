"""How long does a move in oil take to reach UK diesel prices?

Run:  python analysis.py
Makes fuel.db (for queries.sql), prints the results and saves chart.png.
"""
import sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WEEKS = 8

# 1. Load the data and build the database
oil = pd.read_csv("data/brent_daily.csv", parse_dates=["Date"])
fuel = pd.read_csv("data/uk_fuel_weekly.csv", parse_dates=["date"])
con = sqlite3.connect("fuel.db")
pd.DataFrame({"date": oil.Date.dt.strftime("%Y-%m-%d"), "year": oil.Date.dt.year,
              "price": oil.Price}).to_sql("oil", con, index=False, if_exists="replace")
(fuel.assign(date=fuel.date.dt.strftime("%Y-%m-%d"))[["date", "year", "petrol", "diesel"]]
     .to_sql("fuel", con, index=False, if_exists="replace"))

# 2. Run the SQL queries
for q in open("queries.sql").read().split(";"):
    lines = [l for l in q.strip().splitlines() if l]
    if any(l.startswith("select") for l in lines):
        print(next(l for l in lines if l[:4] in [f"-- {n}" for n in range(1, 10)]))
        print(pd.read_sql(q, con).round(2).to_string(index=False), "\n")

# 3. Line the two up. Diesel is surveyed on Mondays, so each Monday is matched
#    with the average oil price of the week BEFORE it (no looking ahead).
price = oil.set_index("Date").Price
week = pd.Timedelta(days=7)
fuel["oil"] = [price[(price.index >= d - week) & (price.index < d)].mean() for d in fuel.date]
fuel["diesel_no_tax"] = fuel.diesel / 1.2 - fuel.diesel_duty      # take off VAT and fuel duty
d_diesel, d_oil = fuel.diesel_no_tax.diff(), fuel.oil.diff()

# 4. Which delay fits best?
lags = pd.Series({k: d_diesel.corr(d_oil.shift(k)) for k in range(WEEKS + 1)})
print("Correlation of weekly changes, by weeks of extra delay")
print(lags.round(2).to_string(), "\n")

# 5. How much of a $1 move has reached diesel after each week, for rises and falls?
def passthrough(rows):
    X = np.column_stack([UP[rows], DOWN[rows], np.ones(len(rows))])
    b = np.linalg.lstsq(X, Y[rows], rcond=None)[0]
    n = WEEKS + 1
    return np.cumsum(b[:n]), np.cumsum(b[n:2 * n])

lagged = lambda s: np.column_stack([s.shift(k) for k in range(WEEKS + 1)])
UP, DOWN, Y = lagged(d_oil.clip(lower=0)), lagged(d_oil.clip(upper=0)), d_diesel.to_numpy()
ok = np.flatnonzero(~np.isnan(UP).any(1) & ~np.isnan(DOWN).any(1) & ~np.isnan(Y))
up, down = passthrough(ok)

# Resample 13-week blocks 2,000 times to see how sure we can be of the gap
rng, B = np.random.default_rng(1), 13
gaps = []
for _ in range(2000):
    s = rng.integers(0, len(ok) - B, len(ok) // B + 1)
    u, d = passthrough(ok[np.concatenate([np.arange(i, i + B) for i in s])[:len(ok)]])
    gaps.append(u - d)
lo, hi = np.percentile(gaps, [2.5, 97.5], axis=0)
print("Pence a litre passed on per $1 move in oil")
print(pd.DataFrame({"rise": up, "fall": down, "gap": up - down, "gap_low": lo, "gap_high": hi}).round(2).to_string(), "\n")

# 6. Simple rule: after a jump of $3 or more, is diesel higher two weeks later?
later = fuel.diesel.shift(-2) - fuel.diesel
jump = later[d_oil >= 3].dropna()
print(f"After a $3+ jump: diesel higher two weeks later {np.mean(jump > 0):.0%} of the time "
      f"({len(jump)} weeks), average {jump.mean():+.1f}p")
print(f"All weeks: {np.mean(later.dropna() > 0):.0%}, average {later.mean():+.1f}p")

# 7. Chart
plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=160)
x = np.arange(WEEKS + 1)
for y, c, name in ((up, "#257de0", "When oil rises"), (down, "#eb6834", "When oil falls")):
    ax.plot(x, y, color=c, lw=2, marker="o", ms=6, mec="white", mew=1.5)
    ax.text(WEEKS + .2, y[-1], name, va="center", fontsize=10, color="#222")
ax.set(xlim=(-.2, WEEKS + 1.9), ylim=(0, .75), xticks=x, xlabel="Weeks after the first survey following the move",
       ylabel="Pence a litre passed on per $1 move")
ax.grid(axis="y", color="#e6e6e6", lw=.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(length=0, colors="#555")
fig.text(.06, .95, "Diesel follows oil up faster than it follows it down", fontsize=14, fontweight="bold")
fig.text(.06, .905, "UK pump diesel before tax, weekly, January 2018 to December 2026", fontsize=10, color="#555")
fig.text(.06, .015, "Sources: DESNZ weekly road fuel prices; EIA Brent spot price.", fontsize=8, color="#777")
fig.subplots_adjust(left=.09, right=.98, top=.86, bottom=.14)
fig.savefig("chart.png")
