"""KRONOS-LIVE: the forward ledger (DESIGN23).

An append-only daily record of what the deployable system (KRONOS-TRADE)
recommended, judged by congruence tests calibrated before the first row
existed. The as-of guarantee is structural: the emit computes from a
committed GENESIS snapshot plus append-only daily BARS — never from a fresh
full-history fetch — so weight reproduction (L1) is exact by construction
and vendor revisions cannot masquerade as strategy drift. Corporate-action
divergences are detected against a small adjusted overlap window and become
explicit RE-ANCHOR events. Fetch failures write loud GAP rows; the silent
cached fallback is forbidden here (gate X35d).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_DIR = os.path.join(ROOT, "live")
GENESIS_DIR = os.path.join(LIVE_DIR, "genesis")
BARS_PATH = os.path.join(LIVE_DIR, "bars.csv")
LEDGER_PATH = os.path.join(LIVE_DIR, "ledger.jsonl")

FIELDS = ("open", "high", "low", "close")
ADJ_TOL = 0.005          # >0.5% divergence on the overlap = corporate action
NY = ZoneInfo("America/New_York")


# ---------------------------------------------------------------------------
# storage
# ---------------------------------------------------------------------------

def _digest(df: pd.DataFrame) -> str:
    return hashlib.sha256(df.to_numpy().tobytes()).hexdigest()[:16]


def write_genesis(ohlc: dict, live_dir: str = LIVE_DIR) -> str:
    """One-time anchor: the OHLC panel the ledger reconstructs from."""
    gdir = os.path.join(live_dir, "genesis")
    os.makedirs(gdir, exist_ok=True)
    for f in FIELDS:
        ohlc[f].to_csv(os.path.join(gdir, f"{f}.csv.gz"), compression="gzip")
    dig = _digest(ohlc["close"])
    with open(os.path.join(gdir, "META.json"), "w") as fh:
        json.dump({"close_digest": dig,
                   "span": [str(ohlc["close"].index[0].date()),
                            str(ohlc["close"].index[-1].date())],
                   "n_tickers": int(ohlc["close"].shape[1])}, fh, indent=1)
    return dig


def reconstruct_panel(live_dir: str = LIVE_DIR,
                      recorded_by: str | None = None) -> dict:
    """genesis + bars (+ re-anchor factors) -> the as-of OHLC panel.

    recorded_by: rebuild from exactly the bars and ledger events recorded on
    or before that date — the input an earlier row actually saw — so a later
    BACKFILL or REANCHOR never changes how an old row reproduces. Bars without
    a `recorded` column were recorded on their own date."""
    gdir = os.path.join(live_dir, "genesis")
    ohlc = {f: pd.read_csv(os.path.join(gdir, f"{f}.csv.gz"),
                           index_col=0, parse_dates=True,
                           float_precision="round_trip") for f in FIELDS}
    bars_path = os.path.join(live_dir, "bars.csv")
    if os.path.exists(bars_path):
        bars = pd.read_csv(bars_path, parse_dates=["date"],
                           float_precision="round_trip")
        if recorded_by is not None:
            rec = (pd.to_datetime(bars["recorded"]) if "recorded" in bars
                   else bars["date"]).fillna(bars["date"])
            bars = bars[rec <= pd.Timestamp(recorded_by)]
        for f in FIELDS:
            wide = bars.pivot(index="date", columns="ticker", values=f)
            wide = wide.reindex(columns=ohlc[f].columns)
            ohlc[f] = pd.concat([ohlc[f], wide]).sort_index()
            ohlc[f] = ohlc[f][~ohlc[f].index.duplicated(keep="last")]
    # apply logged re-anchor factors to history BEFORE each event's anchor date
    # (a REANCHOR anchors at its own date; a BACKFILL names `applies_before`)
    for ev in read_ledger(live_dir):
        if ev.get("status") not in ("REANCHOR", "BACKFILL") or not ev.get("factors"):
            continue
        if recorded_by is not None and ev["date"] > recorded_by:
            continue
        t0 = pd.Timestamp(ev.get("applies_before", ev["date"]))
        for tk, fac in ev["factors"].items():
            if tk in ohlc["close"].columns:
                for f in FIELDS:
                    ohlc[f].loc[ohlc[f].index < t0, tk] *= fac
    return ohlc


def backfill(missing: dict, record_date: str, applies_before: str,
             reason: str, live_dir: str = LIVE_DIR) -> dict:
    """Append bars for a hole in the panel as one logged event (DESIGN23
    amendment, 2026-10-13). `missing` is {field: date x ticker} for the hole
    only, already level-matched by the caller to the raw archived bars after
    it. Names whose genesis level disagrees with the backfill at the hole's
    first edge by more than ADJ_TOL get a re-anchor factor on all history
    before `applies_before`, exactly as a corporate action would."""
    # raw genesis (no bars, no events): later re-anchors scale genesis and the
    # backfilled bars alike, so only the raw ratio at the edge is invariant
    raw = reconstruct_panel(live_dir, recorded_by="1900-01-01")
    edge = pd.Timestamp(applies_before)
    before = raw["close"].loc[raw["close"].index < edge]
    last = before.index[-1]
    if last not in missing["close"].index:
        raise ValueError(f"backfill must include the anchor day {last.date()}")
    ratio = (missing["close"].loc[last] / before.loc[last]).dropna()
    factors = {k: float(v) for k, v in ratio.items() if abs(v - 1.0) > ADJ_TOL}
    hole = {f: v.loc[v.index >= edge] for f, v in missing.items()}
    long = []
    for d in hole["close"].index:
        for tk in hole["close"].columns:
            long.append({"date": d.strftime("%Y-%m-%d"), "ticker": tk,
                         **{f: float(hole[f].loc[d, tk]) for f in FIELDS},
                         "recorded": record_date})
    bars_path = os.path.join(live_dir, "bars.csv")
    old = pd.read_csv(bars_path, float_precision="round_trip") \
        if os.path.exists(bars_path) else pd.DataFrame()
    if len(old) and "recorded" not in old:
        old["recorded"] = old["date"]
    new = pd.concat([old, pd.DataFrame(long)], ignore_index=True)
    new = new.sort_values(["date", "ticker"], kind="mergesort")
    new.to_csv(bars_path, index=False)
    row = {"date": record_date, "status": "BACKFILL",
           "range": [str(hole["close"].index[0].date()),
                     str(hole["close"].index[-1].date())],
           "n_days": int(len(hole["close"])), "applies_before": applies_before,
           "factors": factors, "reason": reason,
           "code_version": code_version()}
    append_row(row, live_dir)
    return row


def append_bar(day: str, bar: pd.DataFrame, live_dir: str = LIVE_DIR,
               recorded: str | None = None) -> None:
    """bar: DataFrame indexed by ticker with columns open/high/low/close.
    recorded: the date of the first decision that may use this bar (default:
    its own date). A bar archived late carries a later date here, so
    reconstruct_panel(recorded_by=...) keeps it out of every earlier row."""
    os.makedirs(live_dir, exist_ok=True)
    rec = bar.reset_index().rename(columns={"index": "ticker"})
    rec.insert(0, "date", day)
    rec["recorded"] = recorded or day
    path = os.path.join(live_dir, "bars.csv")
    if os.path.exists(path):
        with open(path) as fh:
            header = fh.readline().strip().split(",")
        rec = rec[header]
    rec.to_csv(path, mode="a", header=not os.path.exists(path), index=False)


def append_row(row: dict, live_dir: str = LIVE_DIR, name: str = "ledger.jsonl") -> None:
    os.makedirs(live_dir, exist_ok=True)
    with open(os.path.join(live_dir, name), "a") as fh:
        fh.write(json.dumps(row, sort_keys=True, default=float) + "\n")


def read_ledger(live_dir: str = LIVE_DIR, name: str = "ledger.jsonl") -> list[dict]:
    path = os.path.join(live_dir, name)
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def code_version() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, cwd=ROOT,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


# ---------------------------------------------------------------------------
# the session clock (DESIGN23 amendment, 2026-12-30)
# ---------------------------------------------------------------------------

def session_complete(day: str, now_utc: datetime) -> bool:
    """A daily bar is final once its session closed at least 15 minutes ago:
    16:15 New York time. Half-day sessions close earlier, so the rule only
    errs toward waiting."""
    return now_utc >= datetime.combine(date.fromisoformat(day), time(16, 15), NY)


def next_open_utc(day: str) -> datetime:
    """09:30 New York time on the first weekday after `day`. A holiday only
    makes the true next open later, so judging lateness from here errs toward
    LATE, never toward crediting a session the decision missed."""
    d = date.fromisoformat(day) + timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return datetime.combine(d, time(9, 30), NY)


def _observed(d: date) -> date | None:
    """NYSE observance: Sunday -> Monday; Saturday -> Friday, except that a
    Saturday New Year's Day is not observed (that Friday is in the old year)."""
    if d.weekday() == 6:
        return d + timedelta(days=1)
    if d.weekday() == 5:
        return None if (d.month, d.day) == (1, 1) else d - timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """n-th (1-based; -1 = last) weekday (Mon=0) of a month."""
    if n > 0:
        d = date(year, month, 1)
        d += timedelta(days=(weekday - d.weekday()) % 7)
        return d + timedelta(weeks=n - 1)
    d = date(year, month + 1, 1) - timedelta(days=1) if month < 12 else date(year, 12, 31)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def nyse_holidays(year: int) -> set:
    """Full-day NYSE closures from the exchange's standing rules. Unscheduled
    closures (a national day of mourning) cannot be known in advance."""
    a, b, c = year % 19, year // 100, year % 100                 # Easter (Gregorian)
    dd, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - dd - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    q = (a + 11 * h + 22 * m) // 451
    easter = date(year, (h + m - 7 * q + 114) // 31, (h + m - 7 * q + 114) % 31 + 1)
    days = [_observed(date(year, 1, 1)), _nth_weekday(year, 1, 0, 3),
            _nth_weekday(year, 2, 0, 3), easter - timedelta(days=2),
            _nth_weekday(year, 5, 0, -1), _observed(date(year, 7, 4)),
            _nth_weekday(year, 9, 0, 1), _nth_weekday(year, 11, 3, 4),
            _observed(date(year, 12, 25))]
    if year >= 2022:
        days.append(_observed(date(year, 6, 19)))
    return {d for d in days if d is not None}


def previous_weekday(today: date) -> date:
    d = today - timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def _stamp(now_utc: datetime) -> str:
    return now_utc.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def last_archived_day(live_dir: str = LIVE_DIR) -> str:
    """The newest session in genesis + bars."""
    gclose = pd.read_csv(os.path.join(live_dir, "genesis", "close.csv.gz"),
                         index_col=0, parse_dates=True, usecols=[0])
    last = gclose.index.max()
    bars_path = os.path.join(live_dir, "bars.csv")
    if os.path.exists(bars_path):
        last = max(last, pd.to_datetime(pd.read_csv(bars_path, usecols=["date"])["date"]).max())
    return str(last.date())


# ---------------------------------------------------------------------------
# the daily emit
# ---------------------------------------------------------------------------

def detect_adjustment(recent_adj: pd.DataFrame, recon_close: pd.DataFrame,
                      tol: float = ADJ_TOL) -> dict:
    """Compare a small freshly-fetched ADJUSTED window against the
    reconstructed tail. A stable per-ticker ratio far from 1 = corporate
    action (split/dividend re-adjustment). Returns {ticker: factor}."""
    overlap = recent_adj.index.intersection(recon_close.index)[-5:]
    factors = {}
    if len(overlap) < 3:
        return factors
    for tk in recon_close.columns:
        if tk not in recent_adj.columns:
            continue
        ratio = (recent_adj.loc[overlap, tk] / recon_close.loc[overlap, tk]).dropna()
        if len(ratio) >= 3 and abs(ratio.mean() - 1) > tol and ratio.std() < tol:
            factors[tk] = float(ratio.mean())
    return factors


def emit(fetch_bar_fn, recommend_fn, day: str | None = None,
         live_dir: str = LIVE_DIR, now_utc: datetime | None = None) -> dict:
    """One live row. fetch_bar_fn() -> (bar_df, recent_adjusted_close) or
    raises; recommend_fn(ohlc_panel) -> the recommendation dict. Any fetch
    failure produces a GAP row — never a stale row dressed as live.
    Every row carries its wall-clock `recorded_utc`. When the caller passes
    the clock (now_utc), a decision recorded after the next session opened is
    written as LATE: kept for L1, never credited (DESIGN23, 2026-12-30)."""
    day = day or date.today().isoformat()
    stamp = _stamp(now_utc or datetime.now(UTC))
    try:
        bar, recent_adj = fetch_bar_fn()
    except Exception as exc:                              # loud GAP, no fallback
        row = {"date": day, "status": "GAP", "reason": f"fetch: {exc}",
               "recorded_utc": stamp, "code_version": code_version()}
        append_row(row, live_dir)
        return row

    recon = reconstruct_panel(live_dir)
    factors = detect_adjustment(recent_adj, recon["close"])
    if factors:
        append_row({"date": day, "status": "REANCHOR", "factors": factors,
                    "recorded_utc": stamp, "code_version": code_version()}, live_dir)
        recon = reconstruct_panel(live_dir)               # re-read with factors

    append_bar(day, bar, live_dir)
    recon2 = reconstruct_panel(live_dir)                  # panel incl. today
    try:
        rec = recommend_fn(recon2)
    except Exception as exc:
        row = {"date": day, "status": "GAP", "reason": f"compute: {exc}",
               "recorded_utc": stamp, "code_version": code_version()}
        append_row(row, live_dir)
        return row

    late = now_utc is not None and now_utc >= next_open_utc(day)
    row = {
        "date": day, "status": "LATE" if late else "LIVE",
        "as_of": rec["as_of"], "regime": rec["regime"],
        "forecast_vol_ann": float(rec["forecast_portfolio_vol_ann"]),
        "exposure": float(rec["exposure"]),
        "weights": {k: round(float(v), 10)
                    for k, v in rec["target_weights"].items()},
        "input_digest": _digest(recon2["close"]),
        "recorded_utc": stamp,
        "code_version": code_version(),
    }
    append_row(row, live_dir)
    return row


def emit_sessions(fetch_window_fn, recommend_fn, now_utc: datetime,
                  live_dir: str = LIVE_DIR, final: bool = False) -> dict:
    """The daily emit over every completed session the archive lacks
    (DESIGN23 amendment, 2026-12-30). fetch_window_fn() -> ({day: bar_df},
    recent_adjusted_close) or raises. The newest completed session gets a
    decision (LIVE, or LATE if the next session already opened); each older
    missing one becomes a CATCHUP row in both streams with its bar archived
    late and no decision. An in-progress bar is never archived. Returns
    {"rows": [...], "latest": day or None, "loud": bool, "note": str};
    loud means the Action run must fail so the miss is seen. final marks the
    night's last try: it is also loud when the previous weekday, unless an
    NYSE holiday, still has no bar."""
    res = _emit_sessions(fetch_window_fn, recommend_fn, now_utc, live_dir)
    if final and res["note"] != "fetch failed":
        prev = previous_weekday(now_utc.astimezone(NY).date())
        if prev not in nyse_holidays(prev.year) and last_archived_day(live_dir) < prev.isoformat():
            res["loud"] = True
            res["note"] += f"; the night's last try ends with {prev} missing"
    return res


def _emit_sessions(fetch_window_fn, recommend_fn, now_utc: datetime, live_dir: str) -> dict:
    stamp = _stamp(now_utc)
    try:
        bars, recent_adj = fetch_window_fn()
    except Exception as exc:                              # loud GAP, no fallback
        row = {"date": now_utc.astimezone(NY).date().isoformat(), "status": "GAP",
               "reason": f"fetch: {exc}", "recorded_utc": stamp,
               "code_version": code_version()}
        append_row(row, live_dir)
        return {"rows": [row], "latest": None, "loud": True, "note": "fetch failed"}
    last = last_archived_day(live_dir)
    pending = sorted(d for d in bars if d > last and not session_complete(d, now_utc))
    new = sorted(d for d in bars if d > last and session_complete(d, now_utc))
    if not new:
        note = (f"only an in-progress bar ({pending[-1]}); nothing archived" if pending
                else f"no completed session after {last}")
        return {"rows": [], "latest": None, "loud": bool(pending), "note": note}
    latest, rows = new[-1], []
    if len(new) > 1:
        # corporate-action check against the archive BEFORE the catch-up bars
        # (which are already on today's basis), anchored at the first new session
        factors = detect_adjustment(recent_adj, reconstruct_panel(live_dir)["close"])
        if factors:
            ev = {"date": new[0], "applies_before": new[0], "status": "REANCHOR",
                  "factors": factors, "recorded_utc": stamp, "code_version": code_version()}
            append_row(ev, live_dir)
            rows.append(ev)
        for m in new[:-1]:
            append_bar(m, bars[m], live_dir, recorded=latest)
            row = {"date": m, "status": "CATCHUP", "recorded_utc": stamp,
                   "reason": "session not archived on its own night; bar archived "
                             f"late with the {latest} emit; no decision, holdings carry",
                   "code_version": code_version()}
            append_row(row, live_dir)
            append_row(row, live_dir, SHIPPED)
            rows.append(row)
    row = emit(lambda: (bars[latest], recent_adj), recommend_fn, day=latest,
               live_dir=live_dir, now_utc=now_utc)
    rows.append(row)
    loud = len(new) > 1 or row["status"] != "LIVE"
    note = f"{latest}: {row['status']}" + (f"; {len(new) - 1} session(s) caught up late"
                                          if len(new) > 1 else "")
    return {"rows": rows, "latest": latest, "loud": loud, "note": note}


# ---------------------------------------------------------------------------
# congruence checks (DESIGN23 L1-L3; calibrated constants, gate X35)
# ---------------------------------------------------------------------------

def l1_reproduce(row: dict, recommend_fn, live_dir: str = LIVE_DIR,
                 tol: float = 1e-9) -> dict:
    """Recompute the row from the reconstructed as-of panel; must match
    exactly. A digest mismatch means the reconstruction itself changed
    (should be impossible barring repo tampering) and is flagged distinctly."""
    recon = reconstruct_panel(live_dir, recorded_by=row["date"])
    upto = {f: v.loc[:row["date"]] for f, v in recon.items()}
    if _digest(upto["close"]) != row["input_digest"]:
        return {"ok": False, "kind": "DIGEST_MISMATCH"}
    rec = recommend_fn(upto)
    got = {k: float(v) for k, v in rec["target_weights"].items()}
    want = {k: float(v) for k, v in row["weights"].items()}
    keys = set(got) | set(want)
    diff = max(abs(got.get(k, 0.0) - want.get(k, 0.0)) for k in keys) if keys else 0.0
    expo_diff = abs(float(rec["exposure"]) - row["exposure"])
    ok = diff <= tol and expo_diff <= tol
    return {"ok": ok, "kind": "EXACT" if ok else "WEIGHT_DRIFT",
            "max_weight_diff": diff, "exposure_diff": expo_diff}


def l2_null_band(window: int, n_sims: int = 300, seed: int = 11,
                 q: float = 0.95) -> float:
    """95% critical value for trailing mean daily QLIKE under the matched
    world (persistent SV, the DESIGN23 calibration world)."""
    rng = np.random.default_rng(seed)
    ann = np.sqrt(252)
    rho, eta, mu = 0.98, np.sqrt(0.25 * (1 - 0.98 ** 2)), np.log(0.115 / ann)
    stats = np.empty(n_sims)
    for s in range(n_sims):
        h = np.zeros(window)
        for t in range(1, window):
            h[t] = rho * h[t - 1] + eta * rng.normal()
        sig = np.exp(mu + h)
        r = sig * rng.normal(size=window)
        x = (r ** 2 + 1e-12) / sig ** 2
        stats[s] = np.mean(x - np.log(x) - 1.0)
    return float(np.quantile(stats, q))


def l2_vol_tracking(ledger: list[dict], live_dir: str = LIVE_DIR,
                    window: int = 90) -> dict:
    """Trailing mean daily QLIKE of realized portfolio r² vs the ledger's
    forecast variance, against the calibrated null band (power 0.73 @ 90d
    vs a 1.5x vol-engine failure, size ~5%; DESIGN23)."""
    rows = [r for r in ledger if r.get("status") == "LIVE"]
    if len(rows) < 2:
        return {"n": len(rows), "verdict": "INSUFFICIENT"}
    recon = reconstruct_panel(live_dir)
    close = recon["close"]
    rets = close.pct_change()
    qs = []
    for prev, cur in zip(rows[:-1], rows[1:]):
        d = pd.Timestamp(cur["date"])
        if d not in rets.index:
            continue
        w = pd.Series(prev["weights"], dtype=float)
        r_p = float((rets.loc[d].reindex(w.index).fillna(0.0) * w).sum()
                    * prev["exposure"])
        f_var = (prev["forecast_vol_ann"] / np.sqrt(252)) ** 2
        x = (r_p ** 2 + 1e-12) / max(f_var, 1e-12)
        qs.append(x - np.log(x) - 1.0)
    qs = qs[-window:]
    if len(qs) < 20:
        return {"n": len(qs), "verdict": "INSUFFICIENT"}
    stat = float(np.mean(qs))
    crit = l2_null_band(len(qs))
    return {"n": len(qs), "stat": round(stat, 4), "crit95": round(crit, 4),
            "verdict": "BREACH" if stat > crit else "OK"}


def l3_bands(ledger: list[dict], floor: float = 0.0, cap: float = 1.0) -> dict:
    """Exposure inside [floor, cap] on every LIVE row (TRADE: no leverage)."""
    rows = [r for r in ledger if r.get("status") == "LIVE"]
    bad = [r["date"] for r in rows
           if not (floor - 1e-9 <= r["exposure"] <= cap + 1e-9)]
    gaps = [r["date"] for r in ledger if r.get("status") == "GAP"]
    missed = [r["date"] for r in ledger if r.get("status") in ("GAP", "CATCHUP", "LATE")]
    return {"n": len(rows), "band_violations": bad, "n_gaps": len(gaps),
            "n_missed": len(missed), "verdict": "BREACH" if bad else "OK"}


# ---------------------------------------------------------------------------
# realized forward performance (display only — DESIGN23 L4: no pass/fail
# claim before the pre-registered 3-year horizon)
# ---------------------------------------------------------------------------

def forward_returns(ledger: list[dict], close: pd.DataFrame, costs,
                    market: str = "SPY") -> pd.DataFrame:
    """Daily realized net returns of the ledger's own weights.

    Timing: the weights a LIVE row records at close t earn the return over
    (t, t+1] — the same T+1 convention as the backtest. Holdings drift with
    prices while the ledger's target is unchanged; when the target changes
    the book trades to it at close t, costed with the backtest's cost model
    (kronos.backtest._trade_costs) and charged on t+1. The un-invested
    remainder (1 - exposure * sum(w)) is held as cash at zero return. GAP
    days carry the last holdings through. Benchmarks on the same days: SPY,
    and equal-weight over the panel's tickers (daily 1/N, no costs).
    """
    from kronos.backtest import _trade_costs

    live = sorted((r for r in ledger
                   if r.get("status") == "LIVE" and r.get("weights")),
                  key=lambda r: r["date"])
    cols = ["kronos", "spy", "equal_weight"]
    if not live:
        return pd.DataFrame(columns=cols)
    targets = {}
    for r in live:
        w = pd.Series(r["weights"], dtype=float).reindex(close.columns).fillna(0.0)
        targets[pd.Timestamp(r["date"])] = w * float(r.get("exposure", 1.0))
    # a missing price carries its move into the next available close; pandas 3
    # does not forward-fill in pct_change, so fillna(0) alone lost two days
    rets = close.ffill().pct_change()
    dvol = rets.rolling(60).std()
    t0 = min(targets)
    dates = close.index[close.index >= t0]
    pos, last_tgt, rows = None, None, []
    for d_prev, d in zip(dates[:-1], dates[1:]):
        cost = 0.0
        tgt = targets.get(d_prev)
        if tgt is not None and (last_tgt is None
                                or float((tgt - last_tgt).abs().max()) > 1e-6):
            held = pos if pos is not None else pd.Series(0.0, index=close.columns)
            cost = _trade_costs(tgt - held, dvol.loc[d_prev].fillna(0.02), costs)
            pos, last_tgt = tgt.copy(), tgt.copy()
        r = rets.loc[d].fillna(0.0)
        gross = float((pos * r).sum())
        rows.append({"date": d, "kronos": gross - cost,
                     "spy": float(r[market]) if market in r else np.nan,
                     "equal_weight": float(r.mean())})
        pos = pos * (1.0 + r) / (1.0 + gross)
    return pd.DataFrame(rows).set_index("date")[cols]


def performance_summary(fr: pd.DataFrame) -> dict:
    out = {}
    for c in fr.columns:
        s = fr[c].dropna()
        nav = (1.0 + s).cumprod()
        out[c] = {"n_days": int(len(s)),
                  "cum_return": float(nav.iloc[-1] - 1.0) if len(s) else 0.0,
                  "ann_vol": float(s.std() * np.sqrt(252)) if len(s) > 1 else 0.0,
                  "max_dd": float((nav / nav.cummax() - 1.0).min()) if len(s) else 0.0}
    return out


def write_performance(costs, live_dir: str = LIVE_DIR) -> dict:
    """Rebuild live/performance.json from the ledger and the archived bars."""
    ledger = read_ledger(live_dir)
    close = reconstruct_panel(live_dir)["close"]
    fr = forward_returns(ledger, close, costs)
    doc = {
        "first_live": str(fr.index[0].date()) if len(fr) else None,
        "as_of": str(fr.index[-1].date()) if len(fr) else None,
        "system": "KRONOS-TRADE (DESIGN12): unlevered, forecast-vol targeted; "
                  "the ledger's recorded weights, not a re-simulation",
        "conventions": "net of the backtest cost model; weights at close t earn "
                       "(t, t+1]; drift between target changes; cash at 0%; "
                       "benchmarks gross (SPY; daily 1/N over the panel)",
        "status": "display only (DESIGN23 L4): no pass/fail before 3 years",
        "summary": performance_summary(fr),
        "daily": {"dates": [d.strftime("%Y-%m-%d") for d in fr.index],
                  **{c: [round(float(v), 8) for v in fr[c]] for c in fr.columns}},
    }
    with open(os.path.join(live_dir, "performance.json"), "w") as fh:
        json.dump(doc, fh, indent=1)
    return doc


# ---------------------------------------------------------------------------
# the shipped-book stream (DESIGN23 amendment, 2026-10-13): the system the
# README headlines — 1/N backbone, levered overlay, pairs sleeve
# ---------------------------------------------------------------------------

SHIPPED = "shipped_ledger.jsonl"


def shipped_decision(ohlc: dict, cfg) -> dict:
    """The shipped book's decision for the day after the panel's last close:
    exposure, equity holdings, pair-sleeve legs, tomorrow's trading cost and
    financing — everything its next-day net return depends on."""
    from kronos.backtest import run_backtest
    from kronos.data import clean_panel
    from kronos.pairs import run_pairs_sleeve

    if getattr(cfg, "backbone", None) != "ew":
        raise ValueError("the shipped stream tracks the 1/N-backbone default only")
    px = clean_panel(ohlc["close"].copy(), cfg.min_coverage, cfg.max_ffill_days)
    px = px[[c for c in px.columns if c in set(cfg.universe)]]
    regime = pd.Series(0, index=px.index)        # the 1/N backbone never reads it
    bt = run_backtest(px, regime, cfg)
    legs = run_pairs_sleeve(px, [], cfg)["next_legs"]
    e = bt["next_exposure"]
    return {"as_of": str(px.index[-1].date()), "exposure": e,
            "equity_weights": {k: float(v) for k, v in bt["next_weights"].items() if v != 0.0},
            "pair_legs": {k: float(v) for k, v in legs.items()},
            "pairs_gross": float(cfg.pairs_gross_sleeve),
            "next_cost": bt["next_cost"],
            "financing_daily": max(e - 1.0, 0.0) * cfg.financing_rate_ann / 252.0}


def emit_shipped(day: str, cfg, live_dir: str = LIVE_DIR, status: str = "LIVE",
                 now_utc: datetime | None = None) -> dict:
    """Record the shipped book's decision on the panel as it stands after
    today's bar (call after emit()). A failure writes a GAP row. status
    mirrors the main row: LATE decisions are kept but never scored."""
    stamp = _stamp(now_utc or datetime.now(UTC))
    try:
        recon = reconstruct_panel(live_dir)
        dec = shipped_decision(recon, cfg)
    except Exception as exc:
        row = {"date": day, "status": "GAP", "reason": f"compute: {exc}",
               "recorded_utc": stamp, "code_version": code_version()}
        append_row(row, live_dir, SHIPPED)
        return row
    row = {"date": day, "status": status, **dec, "recorded_utc": stamp,
           "input_digest": _digest(recon["close"]), "code_version": code_version()}
    append_row(row, live_dir, SHIPPED)
    return row


def shipped_l1(row: dict, cfg, live_dir: str = LIVE_DIR, tol: float = 1e-12) -> dict:
    """Recompute a shipped row from the panel as recorded by its date."""
    recon = reconstruct_panel(live_dir, recorded_by=row["date"])
    upto = {f: v.loc[:row["as_of"]] for f, v in recon.items()}
    if _digest(upto["close"]) != row["input_digest"]:
        return {"ok": False, "kind": "DIGEST_MISMATCH"}
    dec = shipped_decision(upto, cfg)
    diffs = [abs(dec["exposure"] - row["exposure"]), abs(dec["next_cost"] - row["next_cost"])]
    for key in ("equity_weights", "pair_legs"):
        ks = set(dec[key]) | set(row[key])
        diffs += [abs(dec[key].get(k, 0.0) - row[key].get(k, 0.0)) for k in ks]
    d = max(diffs)
    return {"ok": d <= tol, "kind": "EXACT" if d <= tol else "DECISION_DRIFT", "max_diff": d}


def shipped_returns(rows: list[dict], close: pd.DataFrame) -> pd.Series:
    """Net return of each recorded decision over the next trading day:
    exposure x equity holdings + sleeve x pair legs - cost - financing.
    Through sessions whose row is CATCHUP or LATE the decision's holdings
    carry, drifting with prices, at no new trading cost but with financing
    still charged (DESIGN23, 2026-12-30). Days after a GAP row are missing,
    never filled. A missing price carries its move into the next close."""
    rets = close.ffill().pct_change()
    status = {r.get("date"): r.get("status") for r in rows}
    out = {}
    for r in rows:
        if r.get("status") != "LIVE":
            continue
        later = close.index[close.index > pd.Timestamp(r["as_of"])]
        if not len(later):
            continue
        d = later[0]
        rr = rets.loc[d].fillna(0.0)
        eq = sum(w * float(rr.get(k, 0.0)) for k, w in r["equity_weights"].items())
        pl = sum(w * float(rr.get(k, 0.0)) for k, w in r["pair_legs"].items())
        out[d] = (r["exposure"] * eq + r["pairs_gross"] * pl
                  - r["next_cost"] - r["financing_daily"])
        pos = pd.Series(dtype=float)                      # signed NAV fractions held
        for k, w in r["equity_weights"].items():
            pos[k] = pos.get(k, 0.0) + r["exposure"] * w
        for k, w in r["pair_legs"].items():
            pos[k] = pos.get(k, 0.0) + r["pairs_gross"] * w
        prev = d
        for nxt in later[1:]:
            if status.get(str(prev.date())) not in ("CATCHUP", "LATE"):
                break
            g_prev = float((pos * rets.loc[prev].reindex(pos.index).fillna(0.0)).sum())
            pos = pos * (1.0 + rets.loc[prev].reindex(pos.index).fillna(0.0)) / (1.0 + g_prev)
            g = float((pos * rets.loc[nxt].reindex(pos.index).fillna(0.0)).sum())
            out[nxt] = g - r["financing_daily"]
            prev = nxt
    return pd.Series(out, name="shipped").sort_index()
