"""Gate X35: the KRONOS-LIVE forward-ledger machinery (DESIGN23).

(a) L2 size/power: on matched synthetic worlds the vol-tracking check must
    not fire (~5% size); on a 1.5x vol-defect world at 90d it must fire with
    the pre-registered power (>= 0.6 in this reduced-rep gate; calibrated
    0.73 at full reps).
(b) L1 exactness: a clean emit reproduces exactly; a single perturbed weight
    is caught as WEIGHT_DRIFT; a perturbed archived bar is caught as
    DIGEST_MISMATCH.
(c) GAP path: a failing fetch writes a loud GAP row and appends no bar —
    never a stale row dressed as live.
(d) REANCHOR path: a simulated split (adjusted overlap at 0.5x) produces an
    explicit REANCHOR event, and L1 remains exact afterwards.
(e) L3: an out-of-band exposure row is a BREACH.
(f) BACKFILL: a hole in the archived bars is repaired as a logged event; the
    repaired panel equals the truth, an earlier row still reproduces exactly
    from the input it recorded, and a new row reproduces on the repaired panel.
DESIGN23 amendment (2026-12-30), on a New York clock:
(g) two skipped sessions become CATCHUP rows in both streams, their bars
    archived late with `recorded` = the next decision; the earlier row and the
    new row both reproduce exactly; the run is loud; every row is timestamped.
(h) a run during market hours archives nothing and is loud.
(i) a decision recorded after the next session opened is LATE, and scoring
    ignores it (identical returns with and without it).
(j) a repeated run finds nothing new and is quiet.
(k) a missing price carries its move into the next close (SPY cum exact).
(l) a split seen during a catch-up re-anchors history once: caught-up bars,
    already on the new basis, are not scaled again; L1 stays exact.
(m) holdings carry in both streams: SPY 100 -> 105 over six sessions with two
    sessions missed (CATCHUP) or one decision LATE scores exactly +5% in the
    shipped stream and identically in the main stream; financing is charged
    on carried days; a GAP still ends the shipped carry.
(n) the NYSE holiday rules reproduce the exchange's published 2026 and 2027
    closures; the night's last try is loud when the previous weekday has no
    bar, and quiet when that weekday was a holiday.
Fully synthetic, tmpdir-isolated, no network.
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd

from kronos.live import (
    _digest,
    append_bar,
    append_row,
    backfill,
    emit,
    l1_reproduce,
    l2_null_band,
    l3_bands,
    read_ledger,
    reconstruct_panel,
    write_genesis,
)

rng = np.random.default_rng(4)
TICKERS = ["AA", "BB", "CC"]


def toy_panel(T=260, seed=0):
    r = np.random.default_rng(seed)
    idx = pd.bdate_range("2025-01-02", periods=T)
    close = pd.DataFrame(
        100 * np.exp(np.cumsum(r.normal(0, 0.01, (T, 3)), axis=0)),
        index=idx, columns=TICKERS)
    o = close.shift(1).bfill()
    return {"open": o, "high": close * 1.01, "low": o * 0.99, "close": close}


def toy_recommend(ohlc):
    """Deterministic toy system: inverse-last-close weights, fixed vol/expo."""
    c = ohlc["close"].dropna(how="all")
    last = c.iloc[-1]
    w = (1.0 / last) / (1.0 / last).sum()
    return {"as_of": str(c.index[-1].date()), "regime": "Bull",
            "forecast_portfolio_vol_ann": 0.10, "exposure": 0.9,
            "target_weights": {k: float(v) for k, v in w.items()}}


def make_live_dir(panel):
    d = tempfile.mkdtemp(prefix="kronos_live_gate_")
    write_genesis(panel, live_dir=d)
    return d


def bar_from(panel, i):
    return pd.DataFrame({f: panel[f].iloc[i] for f in ("open", "high", "low", "close")})


# --- (b)+(c)+(d)+(e): ledger mechanics on a toy world ---------------------------
full = toy_panel(T=270, seed=1)
genesis = {f: v.iloc[:260] for f, v in full.items()}
d = make_live_dir(genesis)

for i in range(260, 265):                                   # five clean emits
    day = str(full["close"].index[i].date())
    row = emit(lambda i=i: (bar_from(full, i), full["close"].iloc[i - 6:i + 1]),
               toy_recommend, day=day, live_dir=d)
    assert row["status"] == "LIVE", f"clean emit produced {row['status']}"

ledger = read_ledger(d)
assert len([r for r in ledger if r["status"] == "LIVE"]) == 5

l1 = l1_reproduce(ledger[-1], toy_recommend, live_dir=d)
assert l1["ok"] and l1["kind"] == "EXACT", f"clean L1 failed: {l1}"
print("X35b: clean emit reproduces EXACTLY (5 rows, max diff 0)")

# single perturbed weight -> WEIGHT_DRIFT
bad = dict(ledger[-1]); bad["weights"] = dict(bad["weights"])
bad["weights"][TICKERS[0]] += 1e-6
l1p = l1_reproduce(bad, toy_recommend, live_dir=d)
assert (not l1p["ok"]) and l1p["kind"] == "WEIGHT_DRIFT", l1p
# perturbed archived bar -> DIGEST_MISMATCH
bars_path = os.path.join(d, "bars.csv")
b = pd.read_csv(bars_path)
b.loc[b.index[-1], "close"] *= 1.001
b.to_csv(bars_path, index=False)
l1d = l1_reproduce(ledger[-1], toy_recommend, live_dir=d)
assert l1d["kind"] == "DIGEST_MISMATCH", l1d
b.loc[b.index[-1], "close"] /= 1.001
b.to_csv(bars_path, index=False)
print("X35b: perturbed weight -> WEIGHT_DRIFT; perturbed bar -> DIGEST_MISMATCH")

# GAP path: failing fetch -> loud GAP, no bar appended, no stale row
n_bars_before = len(pd.read_csv(bars_path))
def boom():
    raise RuntimeError("yahoo down")
row = emit(boom, toy_recommend, day="2026-01-09", live_dir=d)
assert row["status"] == "GAP" and "yahoo down" in row["reason"]
assert len(pd.read_csv(bars_path)) == n_bars_before, "GAP appended a bar"
assert read_ledger(d)[-1]["status"] == "GAP"
print("X35c: fetch failure -> loud GAP row, zero bars appended")

# REANCHOR: adjusted overlap at 0.5x for one ticker (a 2:1 split re-adjustment)
i = 265
day = str(full["close"].index[i].date())
adj = full["close"].iloc[i - 6:i + 1].copy()
adj[TICKERS[0]] *= 0.5
row = emit(lambda: (bar_from(full, i), adj), toy_recommend, day=day, live_dir=d)
ledger = read_ledger(d)
kinds = [r["status"] for r in ledger[-2:]]
assert "REANCHOR" in kinds and row["status"] in ("LIVE", "REANCHOR"), kinds
ev = [r for r in ledger if r["status"] == "REANCHOR"][-1]
assert abs(ev["factors"][TICKERS[0]] - 0.5) < 0.01, ev
recon = reconstruct_panel(d)
assert abs(recon["close"].iloc[0][TICKERS[0]]
           / (genesis["close"].iloc[0][TICKERS[0]] * 0.5) - 1) < 1e-9
live_last = [r for r in ledger if r["status"] == "LIVE"][-1]
l1r = l1_reproduce(live_last, toy_recommend, live_dir=d)
assert l1r["ok"], f"L1 not exact after REANCHOR: {l1r}"
print(f"X35d: split detected (factor {ev['factors'][TICKERS[0]]:.3f}), "
      "REANCHOR logged, L1 still EXACT")

# L3 band breach
append_row({"date": "2026-01-12", "status": "LIVE", "exposure": 1.2,
            "weights": {}, "forecast_vol_ann": 0.1, "input_digest": "x",
            "as_of": "2026-01-12", "regime": "Bull", "code_version": "t"}, d)
l3 = l3_bands(read_ledger(d))
assert l3["verdict"] == "BREACH" and "2026-01-12" in l3["band_violations"]
print("X35e: out-of-band exposure -> BREACH")
shutil.rmtree(d)

# --- (f) BACKFILL: a hole in the archived bars, repaired as a logged event ------
# genesis ends at day 199 on an OLDER adjustment basis for one ticker (x0.98,
# as if a dividend had since been back-adjusted); bars resume at day 230, so
# days 200..229 are a hole the reconstruction reads as one return.
full = toy_panel(T=260, seed=3)
old_basis = {f: v.iloc[:200].copy() for f, v in full.items()}
for f in old_basis:
    old_basis[f][TICKERS[0]] *= 0.98
d = make_live_dir(old_basis)
for i in range(230, 240):
    append_bar(str(full["close"].index[i].date()), bar_from(full, i), live_dir=d)
day_a = str(full["close"].index[240].date())
row_a = emit(lambda: (bar_from(full, 240), full["close"].iloc[234:241]),
             toy_recommend, day=day_a, live_dir=d)
assert row_a["status"] == "LIVE"
gapped = reconstruct_panel(d)["close"]
assert (gapped.index[1:] - gapped.index[:-1]).max() > pd.Timedelta(days=20), "hole not planted"

record = str(full["close"].index[241].date())
missing = {f: v.iloc[199:230] for f, v in full.items()}       # anchor day 199 + hole
ev = backfill(missing, record_date=record, applies_before=str(full["close"].index[200].date()),
              reason="toy hole", live_dir=d)
assert ev["status"] == "BACKFILL" and ev["n_days"] == 30, ev
assert set(ev["factors"]) == {TICKERS[0]} and abs(ev["factors"][TICKERS[0]] - 1 / 0.98) < 1e-12, ev
fixed = reconstruct_panel(d)["close"]
truth = full["close"].iloc[:241]
assert list(fixed.index) == list(truth.index), "backfilled panel still has a hole"
err = float((fixed - truth).abs().max().max() / truth.abs().max().max())
assert err < 1e-12, f"repaired panel != truth (rel err {err:.1e})"

# the earlier row still reproduces from the gapped input it actually used ...
l1a = l1_reproduce(row_a, toy_recommend, live_dir=d)
assert l1a["ok"] and l1a["kind"] == "EXACT", f"old row no longer reproduces: {l1a}"
# ... and that requires the as-of rebuild: the full panel would not reproduce it
assert _digest(reconstruct_panel(d)["close"].loc[:day_a]) != row_a["input_digest"]
# a new row is computed on the repaired panel and reproduces too
row_b = emit(lambda: (bar_from(full, 241), full["close"].iloc[235:242]),
             toy_recommend, day=record, live_dir=d)
assert row_b["status"] == "LIVE"
l1b = l1_reproduce(row_b, toy_recommend, live_dir=d)
assert l1b["ok"] and l1b["kind"] == "EXACT", f"post-backfill row: {l1b}"
print("X35f: BACKFILL repairs the hole (panel == truth, basis re-anchored "
      f"x{ev['factors'][TICKERS[0]]:.4f}); the earlier row still reproduces EXACTLY "
      "from its recorded input; the full panel would not; a new row reproduces")
shutil.rmtree(d)

# --- (a) L2 size and power on synthetic tracks ----------------------------------
def l2_stat_track(window, vol_scale, seed):
    """Mean daily QLIKE of a track where realized vol = vol_scale x forecast."""
    r = np.random.default_rng(seed)
    ann = np.sqrt(252)
    rho, eta, mu = 0.98, np.sqrt(0.25 * (1 - 0.98 ** 2)), np.log(0.115 / ann)
    h = np.zeros(window)
    for t in range(1, window):
        h[t] = rho * h[t - 1] + eta * r.normal()
    sig_fc = np.exp(mu + h)
    rets = sig_fc * vol_scale * r.normal(size=window)
    x = (rets ** 2 + 1e-12) / sig_fc ** 2
    return float(np.mean(x - np.log(x) - 1.0))

crit = l2_null_band(90, n_sims=600)
size = np.mean([l2_stat_track(90, 1.0, 10_000 + s) > crit for s in range(200)])
power = np.mean([l2_stat_track(90, 1.5, 20_000 + s) > crit for s in range(200)])
print(f"X35a: L2 @90d — size {size:.2f} (must be <= 0.10), "
      f"power vs 1.5x defect {power:.2f} (must be >= 0.60; registered 0.68)")
assert size <= 0.10, "L2 over-rejects on matched worlds"
assert power >= 0.60, "L2 lacks the pre-registered power at 90d"

# --- (g)-(l): DESIGN23 amendment 2026-12-30 ----------------------------------
from datetime import datetime  # noqa: E402
from datetime import time as dtime  # noqa: E402

from config import CFG  # noqa: E402
from kronos.live import NY, SHIPPED, emit_sessions, forward_returns, next_open_utc  # noqa: E402

W = toy_panel(T=270, seed=1)                     # this block's own world
GEN = {f: v.iloc[:260] for f, v in W.items()}


def day_of(i):
    return str(W["close"].index[i].date())


def at(i, hh, mm=0):
    """New York wall clock on session i's date."""
    return datetime.combine(W["close"].index[i].date(), dtime(hh, mm), NY)


def window(lo, hi, panel=None):
    src = panel or W
    return lambda: ({day_of(i): bar_from(src, i) for i in range(lo, hi + 1)},
                    src["close"].iloc[hi - 6:hi + 1])


d3 = make_live_dir(GEN)
r1 = emit_sessions(window(254, 260), toy_recommend, at(260, 17), live_dir=d3)
assert [x["status"] for x in r1["rows"]] == ["LIVE"] and not r1["loud"], r1
r2 = emit_sessions(window(257, 263), toy_recommend, at(263, 17), live_dir=d3)
assert [(x["date"], x["status"]) for x in r2["rows"]] == [
    (day_of(261), "CATCHUP"), (day_of(262), "CATCHUP"), (day_of(263), "LIVE")], r2
assert r2["loud"], "a caught-up session must fail the run"
led3, ship3 = read_ledger(d3), read_ledger(d3, SHIPPED)
assert [x["date"] for x in ship3 if x["status"] == "CATCHUP"] == [day_of(261), day_of(262)]
assert all("weights" not in x for x in led3 if x["status"] == "CATCHUP"), "CATCHUP made a decision"
rec3 = pd.read_csv(os.path.join(d3, "bars.csv")).groupby("date")["recorded"].first()
assert rec3[day_of(261)] == rec3[day_of(262)] == day_of(263) and rec3[day_of(260)] == day_of(260)
live3 = [x for x in led3 if x["status"] == "LIVE"]
for x in live3:
    assert l1_reproduce(x, toy_recommend, live_dir=d3)["ok"], f"L1 broke for {x['date']}"
pc3 = reconstruct_panel(d3)["close"]
assert np.allclose(pc3.loc[W["close"].index[260:264]], W["close"].iloc[260:264])
assert all("recorded_utc" in x for x in led3 + ship3), "a new row lacks recorded_utc"
print("X35g: two skipped sessions -> CATCHUP rows in both streams, bars archived late "
      "(recorded = next decision); earlier and new rows reproduce exactly; run loud")

n_rows, n_bars = len(read_ledger(d3)), len(pd.read_csv(os.path.join(d3, "bars.csv")))
r3 = emit_sessions(window(258, 264), toy_recommend, at(264, 12), live_dir=d3)
assert r3["rows"] == [] and r3["loud"] and "in-progress" in r3["note"], r3
assert len(read_ledger(d3)) == n_rows and len(pd.read_csv(os.path.join(d3, "bars.csv"))) == n_bars
print("X35h: a run at noon archives nothing (no intraday bar saved as a close) and is loud")

late_at = next_open_utc(day_of(264)) + pd.Timedelta(minutes=30)
r4 = emit_sessions(window(258, 264), toy_recommend, late_at, live_dir=d3)
assert [x["status"] for x in r4["rows"]] == ["LATE"] and r4["loud"], r4
assert l1_reproduce(r4["rows"][0], toy_recommend, live_dir=d3)["ok"], "LATE row must still reproduce"
close3, led3 = reconstruct_panel(d3)["close"], read_ledger(d3)
fr_all = forward_returns(led3, close3, CFG, market="AA")
fr_wo = forward_returns([x for x in led3 if x["status"] != "LATE"], close3, CFG, market="AA")
assert fr_all.equals(fr_wo), "a LATE decision changed the scored returns"
print("X35i: a decision recorded after the next open is LATE; L1 exact; scoring ignores it")

r5 = emit_sessions(window(258, 264), toy_recommend, late_at, live_dir=d3)
assert r5["rows"] == [] and not r5["loud"], r5
print("X35j: a repeated run finds nothing new and is quiet")

idx_k = pd.bdate_range("2026-01-05", periods=6)
cl_k = pd.DataFrame({"SPY": [100.0, 101.0, np.nan, 103.0, 104.0, 105.0],
                     "AA": [50.0, 50.5, 51.0, 51.5, 52.0, 52.5]}, index=idx_k)
fr_k = forward_returns([{"date": str(idx_k[0].date()), "status": "LIVE",
                         "weights": {"SPY": 1.0}, "exposure": 1.0}], cl_k, CFG)
assert abs((1 + fr_k["spy"]).prod() - 1.05) < 1e-12, "a missing price lost its move"
print(f"X35k: SPY with a one-day hole compounds to {(1 + fr_k['spy']).prod() - 1:.4%} (truth 5.0000%)")

split = {f: v.copy() for f, v in W.items()}
for f in split:
    split[f]["AA"] *= 0.5                          # the vendor's new adjusted basis
d4 = make_live_dir(GEN)
emit_sessions(window(254, 260), toy_recommend, at(260, 17), live_dir=d4)
r6 = emit_sessions(window(257, 263, split), toy_recommend, at(263, 17), live_dir=d4)
assert [x["status"] for x in r6["rows"]] == ["REANCHOR", "CATCHUP", "CATCHUP", "LIVE"], r6
assert r6["rows"][0]["date"] == day_of(261) and abs(r6["rows"][0]["factors"]["AA"] - 0.5) < 1e-9
pc4 = reconstruct_panel(d4)["close"]["AA"]
assert np.allclose(pc4.iloc[255:264].to_numpy(), 0.5 * W["close"]["AA"].iloc[255:264].to_numpy()), \
    "the archive and the caught-up bars are not on one basis"
assert l1_reproduce(r6["rows"][-1], toy_recommend, live_dir=d4)["ok"]
print("X35l: a split during a catch-up re-anchors history once at the first new session; "
      "caught-up bars not rescaled; L1 exact")
shutil.rmtree(d3)
shutil.rmtree(d4)

from kronos.live import shipped_returns  # noqa: E402

idx_m = pd.bdate_range("2026-02-02", periods=6)
cl_m = pd.DataFrame({"SPY": [100.0, 101.0, 102.0, 103.0, 104.0, 105.0]}, index=idx_m)


def ship_row(i, status="LIVE", fin=0.0):
    d = str(idx_m[i].date())
    return {"date": d, "as_of": d, "status": status, "exposure": 1.0,
            "equity_weights": {"SPY": 1.0}, "pair_legs": {}, "pairs_gross": 0.0,
            "next_cost": 0.0, "financing_daily": fin}


def miss(i):
    return {"date": str(idx_m[i].date()), "status": "CATCHUP"}


cases = {"every night": [ship_row(i) for i in range(5)],
         "two missed": [ship_row(0), ship_row(1), miss(2), miss(3), ship_row(4)],
         "one late": [ship_row(0), ship_row(1), ship_row(2, "LATE"), ship_row(3), ship_row(4)]}
for name, rows in cases.items():
    sr = shipped_returns(rows, cl_m)
    tot = float((1 + sr).prod() - 1)
    assert len(sr) == 5 and abs(tot - 0.05) < 1e-12, f"shipped, {name}: {tot:.6%} over {len(sr)} days"
fin = 1e-4
sr_f = shipped_returns([ship_row(0, fin=fin), ship_row(1, fin=fin), miss(2), miss(3),
                        ship_row(4, fin=fin)], cl_m)
want = float(np.prod([1 + r - fin for r in cl_m["SPY"].pct_change().iloc[1:]]) - 1)
assert abs(float((1 + sr_f).prod() - 1) - want) < 1e-12, "financing not charged on carried days"
sr_g = shipped_returns([ship_row(0), ship_row(1), {"date": str(idx_m[2].date()), "status": "GAP"},
                        ship_row(4)], cl_m)
assert list(sr_g.index) == [idx_m[1], idx_m[2], idx_m[5]], "a GAP must still end the shipped carry"
main = {k: [dict(r, weights=r["equity_weights"]) if r["status"] in ("LIVE", "LATE") else r
            for r in rows] for k, rows in cases.items()}
fr_m = {k: forward_returns(rows, cl_m, CFG)["kronos"] for k, rows in main.items()}
assert fr_m["two missed"].equals(fr_m["every night"]) and fr_m["one late"].equals(fr_m["every night"])
print("X35m: holdings carry through CATCHUP and LATE in both streams (shipped +5.0000% in all three "
      "cases; financing charged on carried days); a GAP still ends the shipped carry")

from datetime import date as ddate  # noqa: E402

from kronos.live import nyse_holidays  # noqa: E402

pub = {2026: ["01-01", "01-19", "02-16", "04-03", "05-25", "06-19", "07-03", "09-07", "11-26", "12-25"],
       2027: ["01-01", "01-18", "02-15", "03-26", "05-31", "06-18", "07-05", "09-06", "11-25", "12-24"]}
for y, md in pub.items():
    got = sorted(d.isoformat() for d in nyse_holidays(y))
    assert got == [f"{y}-{x}" for x in md], f"{y}: {got}"
assert ddate(2027, 12, 31) not in nyse_holidays(2027), "a Saturday New Year's is not observed"
d5 = make_live_dir(GEN)
emit_sessions(window(254, 260), toy_recommend, at(260, 17), live_dir=d5)
nxt_day = W["close"].index[262].date()                 # two weekdays later; 261 never archived
night_end = datetime.combine(nxt_day, dtime(1, 0), NY)
r7 = emit_sessions(window(254, 260), toy_recommend, night_end, live_dir=d5, final=True)
assert r7["loud"] and "missing" in r7["note"], r7
r8 = emit_sessions(window(254, 260), toy_recommend, night_end, live_dir=d5, final=False)
assert not r8["loud"], "only the last try judges a missing weekday"
hol = datetime.combine(ddate(2026, 11, 27), dtime(1, 0), NY)   # day after Thanksgiving
d6 = make_live_dir({f: v.loc[:"2026-11-25"] for f, v in toy_panel(T=500, seed=2).items()})
r9 = emit_sessions(lambda: ({}, W["close"].iloc[:5]), toy_recommend, hol, live_dir=d6, final=True)
assert not r9["loud"], f"a holiday counted as a miss: {r9}"
shutil.rmtree(d5)
shutil.rmtree(d6)
print("X35n: NYSE holiday rules match the published 2026/2027 closures; the last try is loud "
      "on a missing weekday and quiet after a holiday")

print("\nGATE X35 PASSED")
