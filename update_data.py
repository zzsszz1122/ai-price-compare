#!/usr/bin/env python3
"""从公开聚合源 aiapiprice.com 拉取真实报价，生成 data.json。
只读取公开页面，不登录、不下单。低频运行（每日一次足够）。"""
import html as htmllib
import json
import re
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlparse

BASE = "https://aiapiprice.com"
CATEGORIES = {
    "GPT Plus": ["gpt-plus-finished", "gpt-plus-recharge", "gpt-plus-card"],
    "Claude Pro": ["claude-pro-finished", "claude-pro-recharge"],
    "Claude Max 20x": ["claude-max-20x", "claude-max-20x-finished"],
    "Gemini Pro": ["gemini-pro-finished", "gemini-pro-recharge", "gemini-family"],
    "Grok": ["grok-premium", "grok-super", "grok-plus"],
    "Cursor": ["cursor-pro", "cursor-short"],
    "Codex": ["gpt-codex-points"],
    "接码": ["sms-all", "sms-openai", "sms-long"],
    "虚拟卡": ["vcard"],
    "中转站": ["voucher-balance"],
}
MAX_PER_CATEGORY = 300
SOURCE_MAP = {
    "wzyp.cn": "链动小铺",
    "pay.ldxp.cn": "链动小铺",
    "www.16688.com.cn": "16688卡网",
    "16688.com.cn": "16688卡网",
}


def fetch(slug):
    req = urllib.request.Request(
        f"{BASE}/{slug}",
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", htmllib.unescape(s)).strip()


def parse_page(page_html, category, slug):
    items = []
    rows = re.findall(r'<tr class="js-offer.*?</tr>', page_html, re.S)
    for row in rows:
        price_m = re.search(r"¥\s*([\d,]+\.?\d*)", row)
        if not price_m:
            continue
        price = float(price_m.group(1).replace(",", ""))
        shop_m = re.search(r'sku-shop.*?title="([^"]+)"', row, re.S)
        shop = htmllib.unescape(shop_m.group(1)).strip() if shop_m else "未知店铺"
        desc_m = re.search(r'sku-desc-full">(.*?)</div>', row, re.S)
        if not desc_m:
            desc_m = re.search(r'sku-desc-short[^>]*>(.*?)</span>', row, re.S)
        title = clean(desc_m.group(1)) if desc_m else category
        # 剔除混入的免费号（非 Plus）
        low = title.lower()
        if "非plus" in low or low.startswith("g free"):
            continue
        stock_m = re.search(r"库存\s*(\d+)", row)
        stock = int(stock_m.group(1)) if stock_m else None
        in_stock = 'data-in="1"' in row or "有货" in row
        links = re.findall(r'href="(https?://[^"]+)"', row)
        buy = ""
        for link in links:
            link = htmllib.unescape(link)
            if urlparse(link).netloc != "aiapiprice.com":
                buy = link
                break
        if not buy:
            continue
        host = urlparse(buy).netloc
        source = SOURCE_MAP.get(host, host)
        upd_m = re.search(r"更新\s*([^<]+)", row)
        items.append({
            "category": category,
            "title": title[:160],
            "shop": shop,
            "source": source,
            "price": price,
            "stock": stock,
            "in_stock": in_stock,
            "updated": clean(upd_m.group(1)) if upd_m else "",
            "url": buy,
            "from": f"{BASE}/{slug}",
        })
    return items


def main():
    all_items = []
    for category, slugs in CATEGORIES.items():
        cat_items = []
        for slug in slugs:
            try:
                page = fetch(slug)
                got = parse_page(page, category, slug)
                print(category, slug, len(got))
                cat_items.extend(got)
            except Exception as e:
                print("FAIL", category, slug, e)
            time.sleep(1)
        # 去重（店铺+标题+价格+链接），按价格升序，截断
        seen, deduped = set(), []
        for it in sorted(cat_items, key=lambda x: x["price"]):
            key = (it["shop"], it["title"], it["price"], it["url"])
            if key in seen:
                continue
            seen.add(key)
            deduped.append(it)
        all_items.extend(deduped[:MAX_PER_CATEGORY])
    all_items.sort(key=lambda x: x["price"])
    now = datetime.now(timezone(timedelta(hours=8)))
    data = {
        "updated_at": now.strftime("%Y-%m-%d %H:%M"),
        "source": "aiapiprice.com 公开聚合报价",
        "note": "只聚合信息，购买请前往原站；价格、库存以下单页为准。",
        "items": all_items,
    }
    out = Path(__file__).parent / "data.json"
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    shops = {i["shop"] for i in all_items}
    print(f"total={len(all_items)} shops={len(shops)} in_stock={sum(i['in_stock'] for i in all_items)}")


if __name__ == "__main__":
    main()
