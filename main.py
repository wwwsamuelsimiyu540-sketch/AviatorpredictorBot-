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
chart_history = {p: [(int(last), v)] for p, v in prices.items()}

def tick():
    global last
    now = time.time()
    if now-last >= 3:
        for pair, price in prices.items():
            prices[pair] = max(0.0001, price * (1 + random.uniform(-0.0003,0.0003)))
        for pair, price in prices.items():
            chart_history[pair].append((int(now), price))
            del chart_history[pair][:-120]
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
    options = "".join(f'<option value="{p}">{p}</option>' for p in prices)
    return f"""<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>MT5 Paper Trader</title>
    <style>body{{font-family:Arial;background:#101827;color:white;padding:16px}}section{{background:#202d40;padding:12px;margin:8px 0;border-radius:10px}}button{{padding:10px;margin:4px;background:#16845c;color:white;border:0;border-radius:6px}}td,th{{padding:7px;text-align:left}}table{{width:100%}}</style></head>
    <body><h1>MT5 Paper Trader</h1><p>Simulation only — no real money or live prices.</p>
    <h2>Balance: KES {balance:,.2f}</h2><p>Bot: {'Running' if running else 'Paused'}</p>
    <form method="post"><button name="action" value="start">Start bot</button>
    <button name="action" value="pause">Pause</button><button name="action" value="reset">Reset</button></form>
    <h2>Live simulated price graph</h2>
    <select id="pair">{options}</select><p id="quote">Loading...</p>
    <canvas id="chart" style="width:100%;height:260px;background:#202d40;border-radius:10px"></canvas>
    <p>Prices are simulated and update every 3 seconds while the page is open.</p>
    <script>
    const canvas=document.getElementById('chart'), ctx=canvas.getContext('2d');
    async function draw() {{
      try {{
        const pair=document.getElementById('pair').value;
        const response=await fetch('/prices?pair='+encodeURIComponent(pair),{{cache:'no-store'}});
        const data=await response.json();
        if(pair!==document.getElementById('pair').value || !data.points.length) return;
        const pts=data.points, values=pts.map(p=>p[1]);
        const w=canvas.clientWidth, h=260, dpr=window.devicePixelRatio||1;
        canvas.width=w*dpr; canvas.height=h*dpr; ctx.scale(dpr,dpr);
        const lo=Math.min(...values), hi=Math.max(...values), span=hi-lo||0.00001;
        ctx.strokeStyle='#43536a'; ctx.fillStyle='#b9c7d9'; ctx.font='11px Arial';
        for(let i=0;i<=4;i++) {{
          const y=15+i*(h-45)/4;
          ctx.beginPath(); ctx.moveTo(5,y); ctx.lineTo(w-65,y); ctx.stroke();
          ctx.fillText((hi-i*span/4).toFixed(5),w-62,y+4);
        }}
        ctx.strokeStyle='#42d6a4'; ctx.lineWidth=2; ctx.beginPath();
        pts.forEach((p,i)=>{{const x=5+i*(w-75)/Math.max(1,pts.length-1), y=15+(hi-p[1])/span*(h-45); if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);}});
        ctx.stroke();
        document.getElementById('quote').textContent=pair+'  '+values[values.length-1].toFixed(5)+' (simulated)';
      }} catch(e) {{document.getElementById('quote').textContent='Connection interrupted. Retrying...';}}
    }}
    document.getElementById('pair').addEventListener('change',draw);
    draw(); setInterval(draw,3000);
    </script>
    {cards}<h2>Trade history</h2><table><tr><th>Time</th><th>Pair</th><th>Side</th><th>Simulated KES P/L</th></tr>{rows}</table></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK"); return
        if self.path.split("?")[0] == "/prices":
            tick()
            pair = parse_qs(self.path.partition("?")[2]).get("pair", ["EUR/USD"])[0]
            body = json.dumps({"points": chart_history.get(pair, [])}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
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
            for pair, price in prices.items():
                chart_history[pair] = [(int(time.time()), price)]
        else:
            trade(data.get("pair",[""])[0],action)
        self.send_response(303)
        self.send_header("Location","/")
        self.end_headers()

if __name__ == "__main__":
    HTTPServer(("0.0.0.0",int(os.environ.get("PORT","8000"))),Handler).serve_forever()
