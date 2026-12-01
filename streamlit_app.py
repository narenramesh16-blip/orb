"""Private Streamlit interface to the existing INDstocks ORB engine."""
import re
import threading
import time
from datetime import datetime, time as clock

import streamlit as st

from ultimate_day_trading import Feed, IST, MAX_WATCH, PRESETS, SYMBOL, Upstream, demo

WINDOWS = {1: "09:30–09:33", 2: "09:33–09:36", 3: "09:36–09:39"}
UNIVERSES = {"Nifty 50": "50", "Nifty 100": "100", "Nifty 500": "500", "Custom": None}


class SessionFeed(Feed):
    """Stop the broker connection if the browser stops refreshing this session."""

    def __init__(self, token, symbols):
        super().__init__(token, symbols)
        self.last_seen = time.monotonic()

    def start(self):
        self.running.start()
        threading.Thread(target=self.expire_if_idle, daemon=True).start()

    def expire_if_idle(self):
        while not self.stop.wait(10):
            if time.monotonic() - self.last_seen > 120:
                self.close()

    def snapshot(self):
        self.last_seen = time.monotonic()
        if self.stop.is_set():
            return {"mode": "Idle", "state": "Session expired", "rows": []}
        return super().snapshot()


def replace_feed(token, symbols):
    current = st.session_state.pop("feed", None)
    st.session_state.pop("nifty_result", None)
    if current:
        current.close()
    if token:
        st.session_state.feed = SessionFeed(token, symbols)
        st.session_state.feed.start()


def fmt_time(stamp):
    if stamp is None:
        return "—"
    return datetime.fromtimestamp(stamp, IST).strftime("%H:%M:%S IST")


def fmt_price(value):
    return "—" if value is None else f"₹{value:,.2f}"


def is_fresh(row, snap):
    if not row.get("tick") or snap.get("stream") != "Streaming":
        return False
    now = datetime.fromtimestamp(snap["now"], IST)
    return (
        now.weekday() < 5 and clock(9, 15) <= now.time() < clock(15, 30)
        and 0 <= snap["now"] - row["tick"] <= 15
    )


def price_info(row, snap):
    if snap["mode"] == "Demo":
        return row.get("ltp"), "Sample", row.get("tick")
    if is_fresh(row, snap):
        return row.get("ltp"), "Live stream", row.get("tick")
    if row.get("rest") is not None and (
        row.get("ltp") is None or snap["now"] - row.get("rest_at", 0) <= 40
    ):
        return row["rest"], "REST fetch time", row.get("rest_at")
    if row.get("ltp") is not None:
        return row["ltp"], "Last stream", row.get("tick")
    return None, "—", None


def matches(row, direction, candle_choice):
    confirmations = [bar for bar in row.get("closed_candles", []) if bar["side"]]
    visible = [
        bar for bar in confirmations
        if (direction not in ("Long only", "Short only") or bar["side"] == direction.split()[0].lower())
        and (not candle_choice or bar["window"] == candle_choice)
    ]
    if direction == "All stocks" and not candle_choice:
        return confirmations, True
    if direction == "No breakout":
        return [], not candle_choice and row.get("reviewed") == 3 and not confirmations
    return visible, bool(visible)


def make_rows(snap, direction, candle, sort, term):
    rows = []
    for row in snap["rows"]:
        if term and term not in (row["s"] + " " + row["sector"]).casefold():
            continue
        bars, include = matches(row, direction, candle)
        if not include:
            continue
        orb = row.get("orb") or {}
        price, source, stamp = price_info(row, snap)
        if bars:
            confirming = " / ".join(
                f'{bar["side"].upper()} #{bar["window"]} · {WINDOWS[bar["window"]]} · {fmt_price(bar["close"])}'
                for bar in bars
            )
        elif row.get("mapped") is False:
            confirming = "Unmapped"
        elif row.get("reviewed") == 3:
            confirming = "No breakout"
        else:
            confirming = f'{row.get("reviewed", 0)}/3 candles checked'
        turn = orb["v"] * sum(orb[k] for k in "ohlc") / 4 / 1e7 if orb else None
        data = {
            "Stock": row["s"], "LTP": price, "Price source": source,
            "Timestamp": fmt_time(stamp), "Confirming candle": confirming,
            "OR open": orb.get("o"), "OR high": orb.get("h"), "OR low": orb.get("l"),
            "OR close": orb.get("c"), "OR volume": orb.get("v"), "OR turnover (₹ cr est.)": turn,
            "OR width (%)": (orb["h"] - orb["l"]) / orb["o"] * 100 if orb else None,
            "Day volume": row.get("day_vol"), "Day change (%)": row.get("day_pct"),
        }
        rows.append(data)
    keys = {"Opening volume": "OR volume", "Opening turnover": "OR turnover (₹ cr est.)", "Range width": "OR width (%)"}
    if sort == "Symbol":
        return sorted(rows, key=lambda row: row["Stock"])
    key = keys[sort]
    return sorted(rows, key=lambda row: (row[key] is None, -(row[key] or 0), row["Stock"]))


st.set_page_config(page_title="ULTIMATE DAY TRADING", page_icon="📈", layout="wide")
st.title("ULTIMATE DAY TRADING")
st.caption("NSE cash equity · Opening range 09:15–09:30 IST · Confirmation closes at 09:33, 09:36 and 09:39")
scanner_tab, api_tab, checker_tab = st.tabs(["Scanner", "API & Connections", "Live Checker"])

with scanner_tab:
    label = st.selectbox("Universe", list(UNIVERSES), index=2)
    if label == "Custom":
        raw = st.text_area("NSE symbols", "SBIN, RELIANCE, INFY", help="Separate with commas, spaces or newlines.")
        parsed = [s.removeprefix("NSE:").removesuffix(".NS") for s in re.split(r"[\s,;]+", raw.upper().strip()) if s]
        symbols = tuple(dict.fromkeys(parsed))
        valid = bool(symbols and len(symbols) <= MAX_WATCH and all(SYMBOL.fullmatch(s) for s in symbols))
        if not valid:
            st.error(f"Enter between 1 and {MAX_WATCH} valid NSE symbols.")
    else:
        symbols = tuple(PRESETS[UNIVERSES[label]])
        valid = True
        st.caption(f"{len(symbols)} securities in the bundled NSE constituent snapshot.")

with api_tab:
    st.subheader("INDstocks access token")
    st.markdown("[Generate your access token in INDstocks](https://www.indstocks.com/app/api-trading/access-tokens).")
    with st.form("connect", clear_on_submit=True):
        token = st.text_input("Access token", type="password", max_chars=4096)
        submitted = st.form_submit_button("Connect & test", disabled=not valid)
    if submitted:
        value = token.strip()
        if not re.fullmatch(r"[!-~]{8,4096}", value):
            st.error("Paste your INDstocks access token.")
        else:
            st.session_state.show_demo = False
            replace_feed(value, symbols)
    if st.button("Disconnect"):
        replace_feed(None, ())
        st.session_state.show_demo = False
    st.caption("Your token is kept in memory for this browser session. Paste it again after a browser reload or idle timeout.")

current = st.session_state.get("feed")
if current and valid and tuple(current.symbols) != symbols:
    replace_feed(current.token, symbols)


@st.fragment(run_every="2s")
def scanner():
    current = st.session_state.get("feed")
    if current and current.stop.is_set():
        st.session_state.pop("feed")
        current = None
    if not valid:
        st.info("Use a valid watchlist to enable the scan.")
        return
    snap = current.snapshot() if current else (
        demo() if st.session_state.get("show_demo") else {"mode": "Idle", "state": "Disconnected", "rows": []}
    )
    controls = st.columns(2)
    ready = snap["state"] == "API verified" and not snap.get("scan_active")
    if controls[0].button("Run Scan", type="primary", disabled=not ready):
        current.range_state = "Scan started · preparing the opening range"
        current.scan_requested.set()
        snap = current.snapshot()
    if controls[1].button("Load sample data", disabled=current is not None):
        st.session_state.show_demo = True
        snap = demo()

    if snap["mode"] == "Idle":
        st.info("Paste your token in API & Connections, then open Scanner and tap Run Scan.")
        return
    if snap["mode"] == "Demo":
        st.warning("Sample data")
    else:
        st.caption(f'API: {snap["state"]} · Price stream: {snap.get("stream", "Waiting")}')
        if snap.get("note"):
            st.warning(snap["note"])
        if snap.get("stream_note"):
            st.caption(snap["stream_note"])
        sample = next((r for r in snap["rows"] if r["s"] == snap.get("sample")), None)
        if sample:
            price, source, stamp = price_info(sample, snap)
            st.caption(f'Sample {sample["s"]} · {fmt_price(price)} · {source} · {fmt_time(stamp)}')
        if not snap.get("scan_active"):
            st.info("Tap Run Scan once the connection is verified.")
            return
        st.caption(" · ".join(x for x in [snap.get("range_state"), snap.get("window_state")] if x))

    rows = snap["rows"]
    long_count = sum(any(c["side"] == "long" for c in r.get("closed_candles", [])) for r in rows)
    short_count = sum(any(c["side"] == "short" for c in r.get("closed_candles", [])) for r in rows)
    metrics = st.columns(3)
    metrics[0].metric("Opening ranges", f'{sum(bool(r.get("orb")) for r in rows)} / {len(rows)}')
    metrics[1].metric("Long confirmations", long_count)
    metrics[2].metric("Short confirmations", short_count)
    f1, f2 = st.columns(2)
    direction = f1.selectbox("Signals", ["Breakouts only", "Long only", "Short only", "All stocks", "No breakout"])
    candle = f2.selectbox("Candle", [0, 1, 2, 3], format_func=lambda n: "Any candle" if n == 0 else f"#{n} · {WINDOWS[n]}")
    f3, f4 = st.columns(2)
    sort = f3.selectbox("Sort by", ["Opening volume", "Opening turnover", "Range width", "Symbol"])
    term = f4.text_input("Find a stock or sector").strip().casefold()
    visible = make_rows(snap, direction, candle, sort, term)
    if visible:
        st.dataframe(visible, hide_index=True, width="stretch")
    else:
        st.info("No rows match these filters. Select All stocks to inspect candle coverage.")
    st.caption("Long requires a completed candle close strictly above the opening high. Short requires a close strictly below the opening low.")


with scanner_tab:
    scanner()

@st.fragment(run_every="12s")
def live_checker():
    st.subheader("Nifty 50 · Latest completed 1-minute candle")
    current = st.session_state.get("feed")
    ready = bool(current and current.token and not current.stop.is_set() and current.state == "API verified")
    clicked = st.button("Check latest candle", type="primary", disabled=not ready)
    automatic = st.checkbox("Refresh every 12 seconds", disabled=not ready)
    if not ready:
        st.info("Connect INDstocks in API & Connections first. Run Scan is optional for this check.")
        return
    if clicked or automatic:
        try:
            st.session_state.nifty_result = current.nifty_checker.check(current.token)
        except Upstream as error:
            st.session_state.pop("nifty_result",None)
            st.error(str(error))
            return
    result = st.session_state.get("nifty_result")
    if not result:
        return
    candle = result["candle"]
    if result["status"] == "Current":
        st.success("Current · INDstocks")
    elif result["status"] == "Delayed":
        st.warning(f'Delayed by {result["delay_minutes"]} minute(s) · INDstocks')
    else:
        st.info(result["status"])
    if candle:
        st.write(f'{fmt_time(candle["open_at"])} → {fmt_time(candle["close_at"])}')
        cols = st.columns(4)
        for column, label, field in zip(cols, ("Open","High","Low","Close"), "ohlc"):
            column.metric(label, fmt_price(candle[field]))
    st.caption(f'Checked {fmt_time(result["checked_at"])} · Expected close {fmt_time(result["expected_close"])}')


with checker_tab:
    live_checker()
