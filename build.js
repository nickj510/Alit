const fs = require('fs');
const path = require('path');

const POSTS_DIR = path.join(__dirname, 'posts');
const DIST_DIR = path.join(__dirname, 'dist');
const SITE_NAME = 'GearPick Lab · 실사용 IT·가전·생활템 노트';
const SITE_DESC = '과장 없이 스펙, 유지비, 실사용 기준으로 비교하는 IT·가전·생활용품 리뷰';
const SITE_URL = process.env.SITE_URL || 'https://gearpick-lab.vercel.app';

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function parseFrontmatter(raw) {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/);
  if (!match) return { meta: {}, body: raw };
  const meta = {};
  for (const line of match[1].split(/\r?\n/)) {
    const idx = line.indexOf(':');
    if (idx === -1) continue;
    const k = line.slice(0, idx).trim();
    const v = line.slice(idx + 1).trim().replace(/^["']|["']$/g, '');
    meta[k] = v;
  }
  return { meta, body: match[2].trim() };
}

function renderMarkdown(md) {
  const lines = md.split(/\r?\n/);
  const out = [];
  let inList = false;
  let inTable = false;
  let tableRows = [];

  function flushList() {
    if (inList) {
      out.push('</ul>');
      inList = false;
    }
  }

  function flushTable() {
    if (!inTable) return;
    const html = ['<div class="table-wrap"><table>'];
    tableRows.forEach((row, idx) => {
      if (idx === 1 && row.every(c => /^[-: ]+$/.test(c))) return;
      const tag = idx === 0 ? 'th' : 'td';
      if (idx === 0) html.push('<thead>');
      if (idx === 2) html.push('<tbody>');
      html.push('<tr>' + row.map(c => `<${tag}>${inline(c)}</${tag}>`).join('') + '</tr>');
      if (idx === 0) html.push('</thead>');
    });
    if (tableRows.length > 2) html.push('</tbody>');
    html.push('</table></div>');
    out.push(html.join(''));
    inTable = false;
    tableRows = [];
  }

  function inline(text) {
    let s = escapeHtml(text);
    s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer nofollow">$1</a>');
    return s;
  }

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      flushList();
      flushTable();
      continue;
    }
    if (line.startsWith('|') && line.endsWith('|')) {
      flushList();
      inTable = true;
      const cells = line.slice(1, -1).split('|').map(c => c.trim());
      tableRows.push(cells);
      continue;
    } else {
      flushTable();
    }

    if (line.startsWith('### ')) {
      flushList();
      out.push(`<h3>${inline(line.slice(4))}</h3>`);
    } else if (line.startsWith('## ')) {
      flushList();
      out.push(`<h2>${inline(line.slice(3))}</h2>`);
    } else if (line.startsWith('> ')) {
      flushList();
      out.push(`<blockquote>${inline(line.slice(2))}</blockquote>`);
    } else if (line.startsWith('- ')) {
      if (!inList) {
        out.push('<ul>');
        inList = true;
      }
      out.push(`<li>${inline(line.slice(2))}</li>`);
    } else {
      flushList();
      out.push(`<p>${inline(line)}</p>`);
    }
  }
  flushList();
  flushTable();
  return out.join('\n');
}

const CSS = `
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
`;

function layout({ title, desc, url, body }) {
  return `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>${escapeHtml(title)}</title>
<meta name="description" content="${escapeHtml(desc)}">
<meta property="og:title" content="${escapeHtml(title)}">
<meta property="og:description" content="${escapeHtml(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="${escapeHtml(url)}">
<style>${CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <a class="brand" href="/">GearPick Lab</a>
      <p class="tagline">${escapeHtml(SITE_DESC)}</p>
    </div>
  </header>
  ${body}
  <footer>
    © ${new Date().getFullYear()} GearPick Lab · 본 사이트의 제휴 링크를 통해 구매 시 일정액의 수수료를 제공받을 수 있습니다.
  </footer>
</div>
</body>
</html>`;
}

function build() {
  ensureDir(DIST_DIR);
  ensureDir(path.join(DIST_DIR, 'posts'));

  const files = fs.readdirSync(POSTS_DIR).filter(f => f.endsWith('.md'));
  const posts = files.map(f => {
    const raw = fs.readFileSync(path.join(POSTS_DIR, f), 'utf8');
    const { meta, body } = parseFrontmatter(raw);
    const slug = f.replace(/\.md$/, '');
    return {
      slug,
      title: meta.title || slug,
      desc: meta.description || SITE_DESC,
      category: meta.category || '리뷰',
      date: meta.date || '2026-12-19',
      coupangUrl: meta.coupang_url || '',
      coupangLabel: meta.coupang_label || '쿠팡에서 최저가·후기 확인하기',
      html: renderMarkdown(body)
    };
  }).sort((a, b) => b.date.localeCompare(a.date));

  // Write post pages
  for (const p of posts) {
    const ctaHtml = p.coupangUrl
      ? `<div class="cta-box">
          <div>
            <strong>이 글에서 다룬 추천 제품</strong>
            <div style="font-size:13px;color:var(--muted);margin-top:2px;">실시간 가격과 로켓배송 여부를 바로 확인해 보세요.</div>
          </div>
          <a class="cta-btn" href="${escapeHtml(p.coupangUrl)}" target="_blank" rel="noopener noreferrer nofollow">${escapeHtml(p.coupangLabel)}</a>
        </div>`
      : '';

    const articleBody = `
      <div style="margin-bottom:14px;"><a href="/" style="font-size:13px;color:var(--muted);text-decoration:none;">← 전체 글 목록</a></div>
      <article>
        <div class="meta"><span class="cat-pill">${escapeHtml(p.category)}</span><span>${escapeHtml(p.date)}</span></div>
        <h1>${escapeHtml(p.title)}</h1>
        ${p.html}
        ${ctaHtml}
        <p class="disclosure">※ 이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
      </article>
    `;
    const full = layout({
      title: `${p.title} | GearPick Lab`,
      desc: p.desc,
      url: `${SITE_URL}/posts/${p.slug}`,
      body: articleBody
    });
    fs.writeFileSync(path.join(DIST_DIR, 'posts', `${p.slug}.html`), full, 'utf8');
  }

  // Write index
  const categories = ['전체', ...Array.from(new Set(posts.map(p => p.category)))];
  const chipsHtml = categories.map((c, idx) =>
    `<button class="chip ${idx === 0 ? 'active' : ''}" data-cat="${escapeHtml(c)}">${escapeHtml(c)}</button>`
  ).join('');

  const cardsHtml = posts.map(p => `
    <a class="post-card" href="/posts/${escapeHtml(p.slug)}" data-cat="${escapeHtml(p.category)}">
      <div class="meta"><span class="cat-pill">${escapeHtml(p.category)}</span><span>${escapeHtml(p.date)}</span></div>
      <h2>${escapeHtml(p.title)}</h2>
      <p>${escapeHtml(p.desc)}</p>
    </a>
  `).join('');

  const indexBody = `
    <div class="chips" id="chips">${chipsHtml}</div>
    <div class="grid" id="grid">${cardsHtml}</div>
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
  `;

  fs.writeFileSync(path.join(DIST_DIR, 'index.html'), layout({
    title: SITE_NAME,
    desc: SITE_DESC,
    url: SITE_URL,
    body: indexBody
  }), 'utf8');

  // Write robots.txt & sitemap.xml
  fs.writeFileSync(path.join(DIST_DIR, 'robots.txt'), `User-agent: *\nAllow: /\nSitemap: ${SITE_URL}/sitemap.xml\n`, 'utf8');
  const urls = [SITE_URL, ...posts.map(p => `${SITE_URL}/posts/${p.slug}`)];
  const sitemap = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
    urls.map(u => `  <url><loc>${escapeHtml(u)}</loc></url>`).join('\n') +
    `\n</urlset>\n`;
  fs.writeFileSync(path.join(DIST_DIR, 'sitemap.xml'), sitemap, 'utf8');

  console.log(`Built ${posts.length} posts into ${DIST_DIR}`);
}

build();
