"""MT5-style paper trading simulator. No broker connection or real orders."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
import os, random, time, html, json

PAIRS = {"EUR/USD":1.08,"GBP/USD":1.27,"USD/JPY":150.0,"AUD/USD":0.66,"USD/CAD":1.36}
prices = PAIRS.copy()
balance = 100000.0
history = []
running = False
last = time.time()

def tick():
    global last
    now = time.time()
    if now-last >= 3:
        for pair, price in prices.items():
            prices[pair] = max(0.0001, price * (1 + random.uniform(-0.0003,0.0003)))
        last = now
        if running:
            pair = random.choice(list(prices))
            trade(pair, random.choice(["BUY","SELL"]))

def trade(pair, side):
    global balance
    if pair not in prices or side not in ("BUY","SELL"):
        return
    # Synthetic, immediately settled paper trade; not a market quote.
    pnl = round(random.uniform(-150,150),2)
    balance += pnl
    history.insert(0, (time.strftime("%H:%M:%S"),pair,side,pnl))
    del history[100:]

def page():
    rows = "".join(f"<tr><td>{t}</td><td>{p}</td><td>{s}</td><td>{v:.2f}</td></tr>" for t,p,s,v in history)
    cards = ""
    for pair, price in prices.items():
        cards += f"""<section><h3>{pair}</h3><p>{price:.5f}</p>
        <form method="post"><input type="hidden" name="pair" value="{pair}">
        <button name="action" value="BUY">Buy</button>
        <button name="action" value="SELL">Sell</button></form></section>"""
    return f"""<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
    <meta http-equiv="refresh" content="5"><title>MT5 Paper Trader</title>
    <style>body{{font-family:Arial;background:#101827;color:white;padding:16px}}section{{background:#202d40;padding:12px;margin:8px 0;border-radius:10px}}button{{padding:10px;margin:4px;background:#16845c;color:white;border:0;border-radius:6px}}td,th{{padding:7px;text-align:left}}table{{width:100%}}</style></head>
    <body><h1>MT5 Paper Trader</h1><p>Simulation only — no real money or live prices.</p>
    <h2>Balance: KES {balance:,.2f}</h2><p>Bot: {'Running' if running else 'Paused'}</p>
    <form method="post"><button name="action" value="start">Start bot</button>
    <button name="action" value="pause">Pause</button><button name="action" value="reset">Reset</button></form>
    {cards}<h2>Trade history</h2><table><tr><th>Time</th><th>Pair</th><th>Side</th><th>Simulated KES P/L</th></tr>{rows}</table></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK"); return
        tick()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(page().encode())
    def do_POST(self):
        global running, balance, last
        size = min(int(self.headers.get("Content-Length",0)), 4096)
        data = parse_qs(self.rfile.read(size).decode())
        action = data.get("action",[""])[0]
        if action == "start":
            running = True
            last = time.time()
        elif action == "pause":
            running = False
        elif action == "reset":
            running = False
            balance = 100000.0
            history.clear()
            prices.update(PAIRS)
        else:
            trade(data.get("pair",[""])[0],action)
        self.send_response(303)
        self.send_header("Location","/")
        self.end_headers()

if __name__ == "__main__":
    HTTPServer(("0.0.0.0",int(os.environ.get("PORT","8000"))),Handler).serve_forever()
