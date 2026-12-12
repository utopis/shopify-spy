#!/usr/bin/env python3
"""
AI Commerce Store Spy — Obsidian Dark-Mode Web UI for shopify-spy.
Zero extra dependencies beyond shopify-spy (uses Python stdlib http.server).

Run:
    python3 web_ui.py
Then open http://localhost:8766
"""

from __future__ import annotations

import csv
import io
import json
import os
import statistics
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import shopify_spy as spy

PORT = int(os.environ.get("PORT", "8766"))

HTML_PAGE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AI Commerce Store Spy — Free Koala Inspector Alternative</title>
  <style>
    :root {
      --bg: #0b0d12;
      --bg2: #11151e;
      --card: #141923;
      --ink: #f3f5f8;
      --soft: #c5ccd8;
      --muted: #8490a3;
      --hair: rgba(255,255,255,0.08);
      --hair2: rgba(255,255,255,0.14);
      --accent: #10b981;
      --blue: #3b82f6;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      background-image:
        radial-gradient(900px 500px at 14% -8%, rgba(16,185,129,0.12), transparent 60%),
        radial-gradient(900px 500px at 88% -10%, rgba(59,130,246,0.12), transparent 60%);
      color: var(--ink);
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      font-size: 14px;
      line-height: 1.5;
      min-height: 100vh;
    }
    a { color: inherit; text-decoration: none; }
    .hdr {
      position: sticky; top: 0; z-index: 40;
      background: rgba(11,13,18,0.84);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--hair);
    }
    .wrap { max-width: 1260px; margin: 0 auto; padding: 0 24px; }
    .bar { display: flex; align-items: center; justify-content: space-between; height: 64px; gap: 16px; }
    .brand { display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 15px; }
    .dot { width: 10px; height: 10px; border-radius: 99px; background: linear-gradient(135deg, #10b981, #3b82f6); box-shadow: 0 0 12px rgba(16,185,129,0.75); }
    .pill { font-size: 10px; font-weight: 700; letter-spacing: .08em; padding: 2px 8px; border-radius: 99px; background: rgba(16,185,129,.16); color: #6ee7b7; border: 1px solid rgba(16,185,129,.35); }
    .cta {
      padding: 8px 14px; border-radius: 99px; font-weight: 600; font-size: 13px; color: #fff;
      background: linear-gradient(135deg, #10b981, #2563eb);
      box-shadow: 0 8px 20px -8px rgba(16,185,129,.65);
      white-space: nowrap;
    }
    .hero { padding: 36px 0 20px; }
    .hero h1 { margin: 0 0 8px; font-size: clamp(26px, 3vw, 38px); letter-spacing: -.025em; }
    .hero p { margin: 0; color: var(--muted); max-width: 62ch; }
    .search-row {
      margin-top: 20px; display: flex; flex-wrap: wrap; gap: 10px;
      background: var(--card); border: 1px solid var(--hair2); border-radius: 14px; padding: 10px;
    }
    .search-row input {
      flex: 1; min-width: 240px; padding: 12px 14px; border-radius: 10px;
      border: 1px solid var(--hair); background: var(--bg2); color: var(--ink);
      font-size: 15px; outline: none;
    }
    .search-row input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(16,185,129,.2); }
    .btn {
      padding: 12px 20px; border: 0; border-radius: 10px; font-weight: 700; font-size: 14px; cursor: pointer;
      display: inline-flex; align-items: center; gap: 8px;
    }
    .btn-primary { background: linear-gradient(135deg, #10b981, #059669); color: #fff; }
    .btn-primary:disabled { opacity: .5; cursor: wait; }
    .btn-ghost { background: transparent; border: 1px solid var(--hair2); color: var(--soft); }
    .btn-ghost:hover { background: rgba(255,255,255,.06); color: #fff; }

    .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 22px 0; }
    .stat { background: var(--card); border: 1px solid var(--hair); border-radius: 12px; padding: 14px 16px; }
    .stat .lbl { font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); font-weight: 600; }
    .stat .val { font-size: 24px; font-weight: 700; margin-top: 4px; font-variant-numeric: tabular-nums; }

    .controls { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 16px; }
    .controls input, .controls select {
      padding: 9px 12px; border-radius: 9px; border: 1px solid var(--hair2);
      background: var(--card); color: var(--ink); font-size: 13px; outline: none;
    }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 16px; padding-bottom: 48px; }
    .card {
      background: var(--card); border: 1px solid var(--hair); border-radius: 14px; overflow: hidden;
      display: flex; flex-direction: column; transition: transform .14s ease, border-color .15s;
    }
    .card:hover { transform: translateY(-2px); border-color: rgba(16,185,129,.4); }
    .thumb { aspect-ratio: 1 / 1; background: var(--bg2); overflow: hidden; position: relative; }
    .thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .badge {
      position: absolute; top: 10px; left: 10px; font-size: 11px; font-weight: 700;
      padding: 3px 8px; border-radius: 99px; background: rgba(11,13,18,.82); color: #6ee7b7;
      border: 1px solid rgba(16,185,129,.4); backdrop-filter: blur(6px);
    }
    .body { padding: 12px 14px 14px; display: flex; flex-direction: column; gap: 6px; flex: 1; }
    .title { font-weight: 600; font-size: 14px; line-height: 1.3; color: var(--ink); }
    .meta { font-size: 12px; color: var(--muted); display: flex; justify-content: space-between; align-items: center; margin-top: auto; padding-top: 6px; }
    .price { font-weight: 700; font-size: 15px; color: #34d399; font-variant-numeric: tabular-nums; }
    .msg { padding: 14px 16px; border-radius: 12px; background: var(--card); border: 1px solid var(--hair2); color: var(--soft); margin: 16px 0; }
    .msg.err { border-color: rgba(239,68,68,.4); color: #fca5a5; background: rgba(239,68,68,.1); }
    .hidden { display: none !important; }
    footer { border-top: 1px solid var(--hair); padding: 20px 0 32px; color: var(--muted); font-size: 12.5px; }
    footer .wrap { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 10px; }
  </style>
</head>
<body>
  <header class="hdr">
    <div class="wrap bar">
      <div class="brand"><span class="dot"></span>AI Commerce Store Spy <span class="pill">FREE</span></div>
      <a class="cta" href="https://ai-commerce-community.up.railway.app" target="_blank" rel="noopener">One-Shot Ads with AI →</a>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <h1>Spy on any competitor store for $0/mo</h1>
      <p>Paste any Shopify, WooCommerce, BigCommerce, or Wix store URL to pull their full product catalog, pricing, variants, and product images — with 1-click CSV export.</p>
      <form id="spyForm" class="search-row">
        <input id="storeUrl" type="text" placeholder="e.g. ridge.com or https://gymshark.com" required />
        <button id="spyBtn" class="btn btn-primary" type="submit">Spy Store →</button>
        <button id="csvBtn" class="btn btn-ghost hidden" type="button">Export CSV</button>
      </form>
      <div id="statusBox" class="msg hidden"></div>
    </section>

    <section id="statsRow" class="stats hidden">
      <div class="stat"><div class="lbl">Products Found</div><div id="stCount" class="val">0</div></div>
      <div class="stat"><div class="lbl">Avg Price</div><div id="stAvg" class="val">$0</div></div>
      <div class="stat"><div class="lbl">Price Range</div><div id="stRange" class="val">$0–$0</div></div>
      <div class="stat"><div class="lbl">Platform</div><div id="stPlatform" class="val">—</div></div>
    </section>

    <section id="controlsRow" class="controls hidden">
      <input id="filterInput" type="search" placeholder="Filter products by title or vendor..." style="min-width:260px" />
      <select id="sortSelect">
        <option value="default">Sort: Store Order</option>
        <option value="price-desc">Price: High → Low</option>
        <option value="price-asc">Price: Low → High</option>
        <option value="title">Title: A → Z</option>
      </select>
    </section>

    <section id="grid" class="grid"></section>
  </main>

  <footer>
    <div class="wrap">
      <span>Open Source (MIT) · <a href="https://github.com/utopis/shopify-spy" target="_blank" rel="noopener" style="color:#c5ccd8">utopis/shopify-spy</a></span>
      <a href="https://ai-commerce-community.up.railway.app" target="_blank" rel="noopener" style="color:#6ee7b7;font-weight:600">Want to turn these winning products into 100+ AI ads/week? Join AI Commerce →</a>
    </div>
  </footer>

  <script>
    let allProducts = [];
    let currentDomain = 'store';

    const form = document.getElementById('spyForm');
    const urlInput = document.getElementById('storeUrl');
    const spyBtn = document.getElementById('spyBtn');
    const csvBtn = document.getElementById('csvBtn');
    const statusBox = document.getElementById('statusBox');
    const statsRow = document.getElementById('statsRow');
    const controlsRow = document.getElementById('controlsRow');
    const filterInput = document.getElementById('filterInput');
    const sortSelect = document.getElementById('sortSelect');
    const grid = document.getElementById('grid');

    function showStatus(msg, isErr = false) {
      statusBox.textContent = msg;
      statusBox.className = isErr ? 'msg err' : 'msg';
    }

    function renderGrid() {
      const q = filterInput.value.trim().toLowerCase();
      let list = allProducts.filter(p =>
        !q || (p.title || '').toLowerCase().includes(q) || (p.vendor || '').toLowerCase().includes(q) || (p.product_type || '').toLowerCase().includes(q)
      );
      const sort = sortSelect.value;
      if (sort === 'price-desc') list.sort((a, b) => (b.price || 0) - (a.price || 0));
      if (sort === 'price-asc') list.sort((a, b) => (a.price || 0) - (b.price || 0));
      if (sort === 'title') list.sort((a, b) => (a.title || '').localeCompare(b.title || ''));

      grid.innerHTML = list.map(p => `
        <a class="card" href="${p.url || '#'}" target="_blank" rel="noopener">
          <div class="thumb">
            ${p.image ? `<img src="${p.image}" alt="" loading="lazy" />` : ''}
            ${p.variants > 1 ? `<span class="badge">${p.variants} Variants</span>` : ''}
          </div>
          <div class="body">
            <div class="title">${(p.title || 'Untitled').replace(/</g,'&lt;')}</div>
            <div class="meta">
              <span>${(p.vendor || p.product_type || 'Product').replace(/</g,'&lt;')}</span>
              <span class="price">${p.price != null ? '$' + Number(p.price).toFixed(2) : '—'}</span>
            </div>
          </div>
        </a>
      `).join('');
    }

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const rawUrl = urlInput.value.trim();
      if (!rawUrl) return;
      spyBtn.disabled = true;
      spyBtn.textContent = 'Scraping...';
      showStatus('Scraping ' + rawUrl + ' — pulling catalog, prices, variants & images...');
      grid.innerHTML = '';
      statsRow.classList.add('hidden');
      controlsRow.classList.add('hidden');
      csvBtn.classList.add('hidden');

      try {
        const res = await fetch('/api/scrape', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ url: rawUrl, limit: 250 }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || 'Scrape failed');

        allProducts = data.products || [];
        currentDomain = data.domain || 'store';
        document.getElementById('stCount').textContent = allProducts.length;
        document.getElementById('stAvg').textContent = data.avg_price != null ? '$' + data.avg_price.toFixed(2) : '—';
        document.getElementById('stRange').textContent = data.min_price != null ? `$${data.min_price.toFixed(0)}–$${data.max_price.toFixed(0)}` : '—';
        document.getElementById('stPlatform').textContent = data.platform || 'E-Com';

        if (allProducts.length === 0) {
          showStatus(data.warning || 'No public products found on that URL (store may block catalog endpoints).', true);
        } else {
          statusBox.classList.add('hidden');
          statsRow.classList.remove('hidden');
          controlsRow.classList.remove('hidden');
          csvBtn.classList.remove('hidden');
          renderGrid();
        }
      } catch (err) {
        showStatus(err.message, true);
      } finally {
        spyBtn.disabled = false;
        spyBtn.textContent = 'Spy Store →';
      }
    });

    filterInput.addEventListener('input', renderGrid);
    sortSelect.addEventListener('change', renderGrid);

    csvBtn.addEventListener('click', () => {
      const headers = ['title', 'price', 'variants', 'vendor', 'product_type', 'url', 'image'];
      const rows = [headers.join(',')].concat(
        allProducts.map(p => headers.map(h => JSON.stringify(p[h] ?? '')).join(','))
      );
      const blob = new Blob([rows.join('\n')], { type: 'text/csv' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `${currentDomain}-catalog.csv`;
      a.click();
    });
  </script>
</body>
</html>
"""


def _normalize_item(item: Any) -> dict[str, Any] | None:
    raw = item.model_dump() if hasattr(item, "model_dump") else (dict(item) if isinstance(item, dict) else {})
    title = raw.get("title") or raw.get("name")
    if not title:
        return None
    variants = raw.get("variants") or []
    price = None
    if isinstance(variants, list) and variants:
        first_v = variants[0] if isinstance(variants[0], dict) else {}
        try:
            price = float(first_v.get("price")) if first_v.get("price") is not None else None
        except (TypeError, ValueError):
            price = None
    if price is None and raw.get("price") is not None:
        try:
            price = float(raw.get("price"))
        except (TypeError, ValueError):
            price = None

    images = raw.get("images") or []
    img_url = ""
    if isinstance(images, list) and images:
        first_img = images[0]
        img_url = first_img.get("src", "") if isinstance(first_img, dict) else str(first_img)
    elif raw.get("image"):
        img_url = str(raw.get("image"))

    return {
        "title": title,
        "price": price,
        "variants": len(variants) if isinstance(variants, list) else 1,
        "vendor": raw.get("vendor") or raw.get("brand") or "",
        "product_type": raw.get("product_type") or raw.get("category") or "",
        "url": raw.get("url") or raw.get("product_url") or "",
        "image": img_url,
        "platform": type(item).__name__.replace("ProductItem", ""),
    }


class StoreSpyHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        pass

    def _send_json(self, code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        if self.path != "/api/scrape":
            self._send_json(404, {"error": "Not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "Invalid JSON body"})
            return

        url = str(body.get("url", "")).strip()
        limit = min(500, max(10, int(body.get("limit", 250))))
        if not url:
            self._send_json(400, {"error": "Store URL is required"})
            return

        try:
            run = spy.scrape([url], on_failure="warn")
            products: list[dict[str, Any]] = []
            for item in run:
                norm = _normalize_item(item)
                if norm:
                    products.append(norm)
                if len(products) >= limit:
                    break

            prices = [p["price"] for p in products if p["price"] is not None and p["price"] > 0]
            domain = url.replace("https://", "").replace("http://", "").split("/")[0]
            warning = ""
            if not products and run.result and run.result.failed:
                f = run.result.failed[0]
                warning = f"{f.status}: {f.hint or 'Store could not be scraped.'}"

            self._send_json(200, {
                "domain": domain,
                "platform": products[0]["platform"] if products else "Unknown",
                "products": products,
                "avg_price": round(statistics.mean(prices), 2) if prices else None,
                "min_price": min(prices) if prices else None,
                "max_price": max(prices) if prices else None,
                "warning": warning,
            })
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), StoreSpyHandler)
    url = f"http://localhost:{PORT}"
    print(f"🚀 AI Commerce Store Spy running at {url}")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
