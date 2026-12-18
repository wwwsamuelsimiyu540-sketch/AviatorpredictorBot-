from __future__ import annotations

import os
import threading
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

PAIRS = {"EUR/USD": "EURUSD=X", "GBP/USD": "GBPUSD=X", "USD/JPY": "JPY=X"}
LOCK = threading.Lock()
STATE = {
    "mode": "both",
    "auto_paper": False,
    "risk_pct": 0.5,
    "daily_loss_pct": 2.0,
    "max_positions": 2,
    "starting_balance": 10000.0,
    "balance": 10000.0,
    "positions": [],
    "history": [],
    "pending": [],
    "last_scan": None,
    "last_error": None,
}


def market_data(symbol: str) -> pd.DataFrame:
    data = yf.download(symbol, period="5d", interval="15m", progress=False, auto_adjust=True, threads=False)
    if data is None or data.empty:
        raise RuntimeError("Market data is temporarily unavailable. Try again shortly.")
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    data = data.rename(columns=str.title)
    if "Close" not in data or len(data) < 55:
        raise RuntimeError("Not enough 15-minute candles yet to calculate the indicators.")
    return data.dropna()


def calculate_signal(data: pd.DataFrame) -> dict:
    close = data["Close"].astype(float)
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()

    latest = float(close.iloc[-1])
    r = float(rsi.iloc[-1])
    m = float(macd.iloc[-1] - macd_signal.iloc[-1])
    trend = float(sma20.iloc[-1] - sma50.iloc[-1])
    votes = (1 if r > 50 else -1 if r < 50 else 0) + (1 if m > 0 else -1 if m < 0 else 0) + (1 if trend > 0 else -1 if trend < 0 else 0)
    signal = "BUY" if votes >= 2 else "SELL" if votes <= -2 else "WAIT"
    return {
        "price": latest,
        "rsi": round(r, 2),
        "macd_bias": "Bullish" if m > 0 else "Bearish",
        "trend": "Bullish" if trend > 0 else "Bearish",
        "signal": signal,
        "confidence": round(abs(votes) / 3 * 100),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def scan_all() -> dict:
    results, errors = {}, {}
    for pair, symbol in PAIRS.items():
        try:
            results[pair] = calculate_signal(market_data(symbol))
        except Exception as exc:
            errors[pair] = str(exc)
    with LOCK:
        STATE["last_scan"] = datetime.now(timezone.utc).isoformat()
        STATE["last_error"] = errors or None
        if STATE["auto_paper"]:
            for pair, item in results.items():
                if item["signal"] in ("BUY", "SELL"):
                    open_paper_trade(pair, item)
    return {"markets": results, "errors": errors}


def open_paper_trade(pair: str, item: dict) -> dict:
    if any(p["pair"] == pair for p in STATE["positions"]):
        return {"status": "already_open"}
    if len(STATE["positions"]) >= STATE["max_positions"]:
        return {"status": "position_limit"}
    side = item["signal"]
    price = item["price"]
    # A conservative fixed 0.3% stop and 1.5R target for the initial paper-trading build.
    distance = price * 0.003
    stop = price - distance if side == "BUY" else price + distance
    target = price + distance * 1.5 if side == "BUY" else price - distance * 1.5
    risk_cash = STATE["balance"] * STATE["risk_pct"] / 100
    trade = {
        "id": f'{pair.replace("/", "")}-{int(datetime.now().timestamp())}',
        "pair": pair, "side": side, "entry": price, "stop": stop, "target": target,
        "risk_cash": risk_cash, "opened_at": datetime.now(timezone.utc).isoformat(),
        "status": "OPEN", "source": "PAPER",
    }
    STATE["positions"].append(trade)
    return {"status": "opened", "trade": trade}


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "app": "MT5 BOT TRADER Python"})


@app.get("/api/status")
def status():
    with LOCK:
        return jsonify({
            "mode": STATE["mode"], "auto_paper": STATE["auto_paper"],
            "balance": round(STATE["balance"], 2), "starting_balance": STATE["starting_balance"],
            "positions": STATE["positions"], "history": STATE["history"][-20:],
            "pending": STATE["pending"], "risk_pct": STATE["risk_pct"],
            "daily_loss_pct": STATE["daily_loss_pct"], "max_positions": STATE["max_positions"],
            "last_scan": STATE["last_scan"], "last_error": STATE["last_error"],
        })


@app.get("/api/scan")
def scan():
    return jsonify(scan_all())


@app.post("/api/settings")
def settings():
    payload = request.get_json(silent=True) or {}
    with LOCK:
        if "auto_paper" in payload:
            STATE["auto_paper"] = bool(payload["auto_paper"])
        if "risk_pct" in payload:
            value = float(payload["risk_pct"])
            if not 0.1 <= value <= 1.0:
                return jsonify({"error": "Risk must be between 0.1% and 1.0%."}), 400
            STATE["risk_pct"] = value
    return status()


@app.post("/api/approve")
def approve():
    payload = request.get_json(silent=True) or {}
    pair = payload.get("pair")
    side = payload.get("side")
    if pair not in PAIRS or side not in ("BUY", "SELL"):
        return jsonify({"error": "Invalid pair or trade direction."}), 400
    try:
        item = calculate_signal(market_data(PAIRS[pair]))
        if item["signal"] != side:
            return jsonify({"error": "Signal has changed. Scan again before approving."}), 409
        with LOCK:
            result = open_paper_trade(pair, item)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 503


@app.post("/api/close")
def close_trade():
    payload = request.get_json(silent=True) or {}
    trade_id = payload.get("id")
    try:
        with LOCK:
            trade = next(p for p in STATE["positions"] if p["id"] == trade_id)
            # Closing manually at the entry price in this first version avoids inventing a quote.
            trade["status"] = "CLOSED"
            trade["closed_at"] = datetime.now(timezone.utc).isoformat()
            trade["exit"] = trade["entry"]
            trade["pnl"] = 0.0
            STATE["history"].append(trade)
            STATE["positions"].remove(trade)
        return jsonify({"status": "closed", "trade": trade})
    except StopIteration:
        return jsonify({"error": "Open paper trade not found."}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
