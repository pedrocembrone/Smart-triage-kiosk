"""
Synthetic kiosk triage log + operational KPIs.

Generates a realistic 30-day dataset of self-service triage sessions for a
high-volume public registry office, simulates the desk queue for every ticket,
and prints the KPIs used in the case study.

All data is synthetic. Parameters mirror the interactive prototype
(prototype/index.html) so both tell the same story.

Usage:
    python queue_simulation.py                  # 30 days, default seed
    python queue_simulation.py --days 60 --desks 4 --seed 7
"""

from __future__ import annotations

import argparse
import heapq
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Model parameters (synthetic, chosen to be plausible for a busy branch)
# --------------------------------------------------------------------------

OPEN_HOUR, CLOSE_HOUR = 8, 18

# Relative arrival intensity per opening hour (08:00 ... 17:00)
HOURLY_WEIGHTS = np.array([0.6, 1.0, 1.4, 1.3, 0.9, 0.8, 1.2, 1.3, 1.0, 0.5])

# Monday ... Friday demand multipliers
WEEKDAY_FACTOR = {0: 1.15, 1: 1.05, 2: 1.00, 3: 0.95, 4: 0.90}

MEAN_SESSIONS_PER_DAY = 250

# service: (share of sessions, mean desk minutes, probability of being "not ready")
SERVICES = {
    "Certificates": (0.30, 7, 0.10),
    "Notarization": (0.25, 6, 0.10),
    "Document authentication": (0.17, 4, 0.10),
    "Marriage application": (0.06, 20, 0.18),
    "Birth registration": (0.07, 15, 0.10),
    "Information & status": (0.15, 0, 1.00),  # always answered at the kiosk
}

PRIORITY_SHARE = 0.20  # of ticketed sessions (60+, disability, pregnancy, infant)

# ROI assumptions (illustrative, same as README section 4.3)
DESK_MINUTES_PER_UNPRODUCTIVE_VISIT = 6
DESK_MINUTES_PER_INFO_QUERY = 0  # conservative: info queries are not counted as savings
LOADED_COST_PER_STAFF_HOUR_BRL = 35.0


# --------------------------------------------------------------------------
# Generation
# --------------------------------------------------------------------------

def business_days(n_calendar_days: int, end: pd.Timestamp) -> pd.DatetimeIndex:
    days = pd.date_range(end=end.normalize(), periods=n_calendar_days, freq="D")
    return days[days.dayofweek < 5]


def generate_sessions(day: pd.Timestamp, rng: np.random.Generator) -> pd.DataFrame:
    """Kiosk sessions for one business day (one row per session)."""
    expected = MEAN_SESSIONS_PER_DAY * WEEKDAY_FACTOR[day.dayofweek]
    per_hour = rng.poisson(expected * HOURLY_WEIGHTS / HOURLY_WEIGHTS.sum())

    offsets = np.concatenate([
        (OPEN_HOUR + h) * 3600 + rng.uniform(0, 3600, size=n)
        for h, n in enumerate(per_hour)
    ])
    offsets.sort()
    n = len(offsets)

    names = list(SERVICES)
    shares = np.array([SERVICES[s][0] for s in names])
    service = rng.choice(names, size=n, p=shares / shares.sum())

    p_not_ready = np.array([SERVICES[s][2] for s in service])
    deflected = rng.random(n) < p_not_ready

    mean_min = np.array([SERVICES[s][1] for s in service], dtype=float)
    # Right-skewed service times: most acts are quick, a few take much longer
    duration = rng.gamma(shape=4.0, scale=mean_min * 60 / 4.0)

    is_priority = (~deflected) & (rng.random(n) < PRIORITY_SHARE)

    return pd.DataFrame({
        "timestamp": day + pd.to_timedelta(offsets.round(), unit="s"),
        "service_category": service,
        "is_priority": is_priority,
        "deflected_at_kiosk": deflected,
        "service_duration_sec": np.where(deflected, np.nan, duration.round()),
    })


def simulate_queue(day_df: pd.DataFrame, desks: int) -> pd.Series:
    """
    Multi-desk queue with priority-first, then first-come-first-served.
    Returns wait time in seconds for each ticket (NaN for deflected sessions).
    """
    tickets = day_df[~day_df["deflected_at_kiosk"]].sort_values("timestamp")
    arrive = (tickets["timestamp"] - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
    dur = tickets["service_duration_sec"].to_numpy()
    pri = tickets["is_priority"].to_numpy()

    free = [arrive[0] if len(arrive) else 0.0] * desks  # desk free times (min-heap)
    heapq.heapify(free)
    waiting: list[tuple[int, float, int]] = []  # (0 = priority / 1 = normal, arrival, idx)
    waits = np.full(len(arrive), np.nan)
    i = 0
    while i < len(arrive) or waiting:
        t = free[0]
        if not waiting:
            t = max(t, arrive[i])
        while i < len(arrive) and arrive[i] <= t:
            heapq.heappush(waiting, (0 if pri[i] else 1, arrive[i], i))
            i += 1
        _, arr, k = heapq.heappop(waiting)
        start = max(heapq.heappop(free), arr)
        waits[k] = start - arr
        heapq.heappush(free, start + dur[k])

    out = pd.Series(np.nan, index=day_df.index)
    out.loc[tickets.index] = waits.round()
    return out


def build_dataset(days: int, desks: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frames = []
    for day in business_days(days, pd.Timestamp.today()):
        d = generate_sessions(day, rng)
        d["wait_time_sec"] = simulate_queue(d, desks)
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    return df[["timestamp", "service_category", "is_priority", "deflected_at_kiosk",
               "wait_time_sec", "service_duration_sec"]]


# --------------------------------------------------------------------------
# Analysis
# --------------------------------------------------------------------------

def kpis(df: pd.DataFrame) -> dict:
    tickets = df[~df["deflected_at_kiosk"]]
    n_days = df["timestamp"].dt.date.nunique()
    hourly = df.groupby(df["timestamp"].dt.hour).size() / n_days

    not_ready = df["deflected_at_kiosk"] & (df["service_category"] != "Information & status")
    info = df["service_category"] == "Information & status"
    desk_minutes_saved = (not_ready.sum() * DESK_MINUTES_PER_UNPRODUCTIVE_VISIT
                          + info.sum() * DESK_MINUTES_PER_INFO_QUERY)
    staff_hours_month = desk_minutes_saved / 60 / n_days * 21

    return {
        "business_days": n_days,
        "sessions": len(df),
        "sessions_per_day": len(df) / n_days,
        "deflection_rate": df["deflected_at_kiosk"].mean(),
        "awt_min": tickets["wait_time_sec"].mean() / 60,
        "awt_p90_min": tickets["wait_time_sec"].quantile(0.9) / 60,
        "awt_priority_min": tickets.loc[tickets["is_priority"], "wait_time_sec"].mean() / 60,
        "awt_normal_min": tickets.loc[~tickets["is_priority"], "wait_time_sec"].mean() / 60,
        "peak_hour": int(hourly.idxmax()),
        "peak_hour_load": hourly.max(),
        "staff_hours_saved_per_month": staff_hours_month,
        "value_freed_per_month_brl": staff_hours_month * LOADED_COST_PER_STAFF_HOUR_BRL,
    }


def report(df: pd.DataFrame) -> str:
    k = kpis(df)
    tickets = df[~df["deflected_at_kiosk"]]

    mix = (df.groupby("service_category")
             .agg(sessions=("timestamp", "size"),
                  deflection_rate=("deflected_at_kiosk", "mean"))
             .assign(share=lambda x: x["sessions"] / x["sessions"].sum())
             .sort_values("sessions", ascending=False))
    wait_by_service = (tickets.groupby("service_category")["wait_time_sec"]
                       .agg(["mean", lambda s: s.quantile(0.9)]) / 60)
    wait_by_service.columns = ["awt_min", "p90_min"]
    hourly = (df.assign(hour=df["timestamp"].dt.hour)
                .groupby("hour")
                .agg(sessions=("timestamp", "size"),
                     awt_min=("wait_time_sec", lambda s: s.mean() / 60)))
    hourly["sessions"] = hourly["sessions"] / k["business_days"]
    weekday = (df.assign(weekday=df["timestamp"].dt.day_name())
                 .groupby("weekday").size() / df.assign(d=df["timestamp"].dt.date)
                 .groupby(df["timestamp"].dt.day_name())["d"].nunique())

    lines = [
        "KIOSK TRIAGE: OPERATIONAL KPIs (synthetic data)",
        "=" * 52,
        f"Business days analysed        {k['business_days']}",
        f"Kiosk sessions                {k['sessions']:,} ({k['sessions_per_day']:.0f}/day)",
        f"Deflection rate               {k['deflection_rate']:.1%}  (resolved at the kiosk)",
        f"Average wait time (AWT)       {k['awt_min']:.1f} min   p90 {k['awt_p90_min']:.1f} min",
        f"  priority / normal           {k['awt_priority_min']:.1f} / {k['awt_normal_min']:.1f} min",
        f"Peak hour                     {k['peak_hour']}:00 ({k['peak_hour_load']:.0f} sessions/day avg)",
        "",
        "ROI MODEL (illustrative assumptions, see README 4.3)",
        f"Staff hours freed per month   {k['staff_hours_saved_per_month']:.0f} h",
        f"Value of freed desk capacity  R$ {k['value_freed_per_month_brl']:,.0f} / month "
        f"at R$ {LOADED_COST_PER_STAFF_HOUR_BRL:.0f}/h",
        "",
        "SERVICE MIX",
        mix.to_string(formatters={"share": "{:.1%}".format, "deflection_rate": "{:.1%}".format}),
        "",
        "WAIT TIME BY SERVICE (tickets only, minutes)",
        wait_by_service.round(1).to_string(),
        "",
        "LOAD BY HOUR (avg sessions per day, AWT in minutes)",
        hourly.round(1).to_string(),
        "",
        "AVG SESSIONS BY WEEKDAY",
        weekday.reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]).round(0).to_string(),
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=30, help="calendar days to simulate (weekends skipped)")
    ap.add_argument("--desks", type=int, default=4, help="service desks open")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "output")
    args = ap.parse_args()

    df = build_dataset(args.days, args.desks, args.seed)
    args.out.mkdir(parents=True, exist_ok=True)
    csv_path = args.out / "kiosk_triage_logs.csv"
    df.to_csv(csv_path, index=False)

    text = report(df)
    (args.out / "kpi_summary.txt").write_text(text, encoding="utf-8")
    print(text)
    print(f"\nSaved {len(df):,} rows to {csv_path}")


if __name__ == "__main__":
    main()
