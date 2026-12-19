#!/usr/bin/env python3
"""GearPick Lab static site builder for GitHub Pages.

Python port of build.js. Same design, layout, SEO meta and Coupang Partners
disclosure, but written for a project GitHub Pages site served under a
subpath (https://nickj510.github.io/Alit/): every internal link is relative
and canonical/og:url/sitemap use the /Alit/ base URL.

Usage:
    python3 build.py            # outputs to ./docs
    SITE_URL=https://example.com python3 build.py
"""
import os
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POSTS_DIR = ROOT / "posts"
DIST_DIR = ROOT / "docs"
SITE_NAME = "GearPick Lab · 실사용 IT·가전·생활템 노트"
SITE_DESC = "과장 없이 스펙, 유지비, 실사용 기준으로 비교하는 IT·가전·생활용품 리뷰"
SITE_URL = os.environ.get("SITE_URL", "https://nickj510.github.io/Alit").rstrip("/")
YEAR = datetime.now().year


def escape_html(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def parse_frontmatter(raw):
    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$", raw)
    if not m:
        return {}, raw
    meta = {}
    for line in re.split(r"\r?\n", m.group(1)):
        idx = line.find(":")
        if idx == -1:
            continue
        k = line[:idx].strip()
        v = re.sub(r'^["\']|["\']$', "", line[idx + 1 :].strip())
        meta[k] = v
    return meta, m.group(2).strip()


def _inline(text):
    s = escape_html(text)
    s = re.sub(r"\*\*(.+?)\*\*", lambda m: "<strong>" + m.group(1) + "</strong>", s)
    s = re.sub(r"`([^`]+)`", lambda m: "<code>" + m.group(1) + "</code>", s)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        lambda m: '<a href="'
        + m.group(2)
        + '" target="_blank" rel="noopener noreferrer nofollow">'
        + m.group(1)
        + "</a>",
        s,
    )
    return s


def render_markdown(md):
    out = []
    in_list = False
    in_table = False
    table_rows = []

    def flush_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    def flush_table():
        nonlocal in_table, table_rows
        if not in_table:
            return
        html = ['<div class="table-wrap"><table>']
        for idx, row in enumerate(table_rows):
            if idx == 1 and all(re.fullmatch(r"[-: ]+", c) for c in row):
                continue
            tag = "th" if idx == 0 else "td"
            if idx == 0:
                html.append("<thead>")
            if idx == 2:
                html.append("<tbody>")
            html.append(
                "<tr>"
                + "".join(
                    "<" + tag + ">" + _inline(c) + "</" + tag + ">" for c in row
                )
                + "</tr>"
            )
            if idx == 0:
                html.append("</thead>")
        if len(table_rows) > 2:
            html.append("</tbody>")
        html.append("</table></div>")
        out.append("".join(html))
        in_table = False
        table_rows = []

    for raw_line in re.split(r"\r?\n", md):
        line = raw_line.strip()
        if not line:
            flush_list()
            flush_table()
            continue
        if line.startswith("|") and line.endswith("|"):
            flush_list()
            in_table = True
            cells = [c.strip() for c in line[1:-1].split("|")]
            table_rows.append(cells)
            continue
        else:
            flush_table()

        if line.startswith("### "):
            flush_list()
            out.append("<h3>" + _inline(line[4:]) + "</h3>")
        elif line.startswith("## "):
            flush_list()
            out.append("<h2>" + _inline(line[3:]) + "</h2>")
        elif line.startswith("> "):
            flush_list()
            out.append("<blockquote>" + _inline(line[2:]) + "</blockquote>")
        elif line.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>" + _inline(line[2:]) + "</li>")
        else:
            flush_list()
            out.append("<p>" + _inline(line) + "</p>")
    flush_list()
    flush_table()
    return "\n".join(out)


CSS = """
:root {
  --bg: #F7F8FA;
  --card: #FFFFFF;
  --fill: #F1F3F5;
  --text: #111315;
  --muted: #5C6470;
  --accent: #111315;
  --accent-text: #FFFFFF;
  --border: #E5E7EB;
  --cta: #2563EB;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0F1115;
    --card: #181B21;
    --fill: #22262E;
    --text: #F3F4F6;
    --muted: #A1A9B8;
    --accent: #F3F4F6;
    --accent-text: #111315;
    --border: #2A2F3A;
    --cta: #3B82F6;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Apple SD Gothic Neo", sans-serif;
  line-height: 1.65;
  word-break: keep-all;
}
a { color: inherit; }
.wrap { max-width: 860px; margin: 0 auto; padding: 20px 16px 60px; }
header {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 12px 0 24px; border-bottom: 1px solid var(--border); margin-bottom: 24px;
}
.brand { font-size: 20px; font-weight: 800; text-decoration: none; letter-spacing: -0.02em; }
.tagline { font-size: 13px; color: var(--muted); margin: 4px 0 0; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 20px; }
.chip {
  padding: 7px 14px; border-radius: 999px; background: var(--card); border: 1px solid var(--border);
  font-size: 13px; font-weight: 600; text-decoration: none; cursor: pointer;
}
.chip.active { background: var(--accent); color: var(--accent-text); border-color: var(--accent); }
.grid { display: grid; grid-template-columns: 1fr; gap: 14px; }
.post-card {
  display: block; background: var(--card); border: 1px solid var(--border); border-radius: 16px;
  padding: 20px; text-decoration: none; transition: transform .15s ease;
}
.post-card:hover { transform: translateY(-2px); }
.meta { font-size: 12px; color: var(--muted); display: flex; gap: 10px; align-items: center; margin-bottom: 8px; }
.cat-pill { background: var(--fill); padding: 3px 9px; border-radius: 999px; font-weight: 600; color: var(--text); }
.post-card h2 { margin: 0 0 8px; font-size: 19px; line-height: 1.35; }
.post-card p { margin: 0; font-size: 14px; color: var(--muted); }
article {
  background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 26px 22px;
}
article h1 { margin: 0 0 12px; font-size: 26px; line-height: 1.3; letter-spacing: -0.02em; }
article h2 { margin: 28px 0 10px; font-size: 20px; }
article h3 { margin: 20px 0 8px; font-size: 17px; }
article p { margin: 0 0 14px; font-size: 15.5px; }
article ul { margin: 0 0 16px; padding-left: 20px; }
article li { margin-bottom: 6px; font-size: 15.5px; }
article blockquote {
  margin: 16px 0; padding: 12px 16px; background: var(--fill); border-radius: 12px; color: var(--muted);
}
.table-wrap { overflow-x: auto; margin: 16px 0; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }
th { font-weight: 700; background: var(--fill); }
.cta-box {
  margin: 26px 0 16px; padding: 18px; border-radius: 14px; background: var(--fill);
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
}
.cta-btn {
  display: inline-block; padding: 11px 18px; border-radius: 10px; background: var(--cta);
  color: #FFFFFF; font-weight: 700; font-size: 14px; text-decoration: none;
}
.disclosure {
  margin-top: 24px; padding-top: 16px; border-top: 1px solid var(--border);
  font-size: 12.5px; color: var(--muted);
}
footer { margin-top: 40px; text-align: center; font-size: 12.5px; color: var(--muted); }
"""


def layout(title, desc, url, body, root="./"):
    """root is the relative prefix that points to the site index (the /Alit/ base)."""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape_html(title)}</title>
<meta name="description" content="{escape_html(desc)}">
<link rel="canonical" href="{escape_html(url)}">
<meta property="og:title" content="{escape_html(title)}">
<meta property="og:description" content="{escape_html(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{escape_html(url)}">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <a class="brand" href="{root}">GearPick Lab</a>
      <p class="tagline">{escape_html(SITE_DESC)}</p>
    </div>
  </header>
  {body}
  <footer>
    © {YEAR} GearPick Lab · 본 사이트의 제휴 링크를 통해 구매 시 일정액의 수수료를 제공받을 수 있습니다.
  </footer>
</div>
</body>
</html>"""


INDEX_SCRIPT = """
    <script>
      document.getElementById('chips').addEventListener('click', function (e) {
        const btn = e.target.closest('.chip');
        if (!btn) return;
        const cat = btn.dataset.cat;
        document.querySelectorAll('.chip').forEach(b => b.classList.toggle('active', b === btn));
        document.querySelectorAll('.post-card').forEach(c => {
          c.style.display = (cat === '전체' || c.dataset.cat === cat) ? 'block' : 'none';
        });
      });
    </script>
  """


def build():
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "posts").mkdir(parents=True, exist_ok=True)

    files = sorted(f for f in os.listdir(POSTS_DIR) if f.endswith(".md"))
    posts = []
    for f in files:
        raw = (POSTS_DIR / f).read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        slug = re.sub(r"\.md$", "", f)
        posts.append(
            {
                "slug": slug,
                "title": meta.get("title") or slug,
                "desc": meta.get("description") or SITE_DESC,
                "category": meta.get("category") or "리뷰",
                "date": meta.get("date") or "2026-12-19",
                "coupang_url": meta.get("coupang_url") or "",
                "coupang_label": meta.get("coupang_label")
                or "쿠팡에서 최저가·후기 확인하기",
                "html": render_markdown(body),
            }
        )
    posts.sort(key=lambda p: p["date"], reverse=True)

    # Post pages: docs/posts/<slug>.html  (relative to /Alit/posts/)
    for p in posts:
        if p["coupang_url"]:
            cta_html = (
                '<div class="cta-box">\n'
                "          <div>\n"
                "            <strong>이 글에서 다룬 추천 제품</strong>\n"
                '            <div style="font-size:13px;color:var(--muted);margin-top:2px;">실시간 가격과 로켓배송 여부를 바로 확인해 보세요.</div>\n'
                "          </div>\n"
                '          <a class="cta-btn" href="'
                + escape_html(p["coupang_url"])
                + '" target="_blank" rel="noopener noreferrer nofollow">'
                + escape_html(p["coupang_label"])
                + "</a>\n"
                "        </div>"
            )
        else:
            cta_html = ""

        article_body = (
            '\n      <div style="margin-bottom:14px;"><a href="../" style="font-size:13px;color:var(--muted);text-decoration:none;">← 전체 글 목록</a></div>\n'
            "      <article>\n"
            '        <div class="meta"><span class="cat-pill">'
            + escape_html(p["category"])
            + "</span><span>"
            + escape_html(p["date"])
            + "</span></div>\n"
            "        <h1>"
            + escape_html(p["title"])
            + "</h1>\n"
            "        "
            + p["html"]
            + "\n        "
            + cta_html
            + '\n        <p class="disclosure">※ 이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>\n'
            "      </article>\n    "
        )
        full = layout(
            title=p["title"] + " | GearPick Lab",
            desc=p["desc"],
            url=SITE_URL + "/posts/" + p["slug"] + ".html",
            body=article_body,
            root="../",
        )
        (DIST_DIR / "posts" / (p["slug"] + ".html")).write_text(full, encoding="utf-8")

    # Index page: docs/index.html
    categories = ["전체"]
    for p in posts:
        if p["category"] not in categories:
            categories.append(p["category"])
    chips_html = "".join(
        '<button class="chip '
        + ("active" if idx == 0 else "")
        + '" data-cat="'
        + escape_html(c)
        + '">'
        + escape_html(c)
        + "</button>"
        for idx, c in enumerate(categories)
    )
    cards_html = "".join(
        '\n    <a class="post-card" href="posts/'
        + escape_html(p["slug"])
        + '.html" data-cat="'
        + escape_html(p["category"])
        + '">\n      <div class="meta"><span class="cat-pill">'
        + escape_html(p["category"])
        + "</span><span>"
        + escape_html(p["date"])
        + "</span></div>\n      <h2>"
        + escape_html(p["title"])
        + "</h2>\n      <p>"
        + escape_html(p["desc"])
        + "</p>\n    </a>\n  "
        for p in posts
    )
    index_body = (
        '\n    <div class="chips" id="chips">'
        + chips_html
        + '</div>\n    <div class="grid" id="grid">'
        + cards_html
        + "</div>"
        + INDEX_SCRIPT
    )
    (DIST_DIR / "index.html").write_text(
        layout(
            title=SITE_NAME,
            desc=SITE_DESC,
            url=SITE_URL + "/",
            body=index_body,
            root="./",
        ),
        encoding="utf-8",
    )

    # robots.txt, sitemap.xml, .nojekyll
    (DIST_DIR / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + SITE_URL + "/sitemap.xml\n",
        encoding="utf-8",
    )
    urls = [SITE_URL + "/"] + [
        SITE_URL + "/posts/" + p["slug"] + ".html" for p in posts
    ]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join("  <url><loc>" + escape_html(u) + "</loc></url>" for u in urls)
        + "\n</urlset>\n"
    )
    (DIST_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Built {len(posts)} posts into {DIST_DIR}")


if __name__ == "__main__":
    build()
