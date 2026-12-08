// Builds the course as a static HTML site in ../docs (servable by GitHub Pages from /docs).
// Usage: cd site && npm install && npm run build
// The Markdown files stay the single source; this script only renders them. Links between
// chapters become .html links, links to code/ and datasets/ point to the files on GitHub,
// headings get GitHub-compatible ids so every existing #anchor keeps working.
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, posix, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import MarkdownIt from 'markdown-it';
import GithubSlugger from 'github-slugger';
import hljs from 'highlight.js';

const SITE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(SITE, '..');
const OUT = join(ROOT, 'docs');
const REPO = 'https://github.com/yaadestan/light-ml-tutorial/blob/main/';

// Reading order: the sidebar, the prev/next links and the build all follow it.
const PAGES = [
  { src: 'README.md', out: 'index.html', group: 'شروع' },
  { src: '00-introduction.md', group: 'شروع' },
  { src: '00-setup.md', group: 'شروع' },
  { src: '00a-python-for-data.md', group: 'شروع' },
  { src: '01-stats-ml-fundamentals.md', group: 'مبانی' },
  { src: '02-text-classification.md', group: 'فصل‌ها' },
  { src: '03-fuzzy-matching.md', group: 'فصل‌ها' },
  { src: '04-anomaly-detection.md', group: 'فصل‌ها' },
  { src: '05-forecasting.md', group: 'فصل‌ها' },
  { src: '06-recurring-events.md', group: 'فصل‌ها' },
  { src: '07-quantile-suggestions.md', group: 'فصل‌ها' },
  { src: '08-calibration.md', group: 'فصل‌ها' },
  { src: '09-model-lifecycle.md', group: 'فصل‌ها' },
  { src: '10-capstone.md', group: 'فصل‌ها' },
  { src: '11-what-next.md', group: 'فصل‌ها' },
  { src: 'project/README.md', out: 'project/index.html', group: 'پروژه‌ی واقعی' },
  { src: 'project/01-messy-data.md', group: 'پروژه‌ی واقعی' },
  { src: 'project/02-labels-and-leakage.md', group: 'پروژه‌ی واقعی' },
  { src: 'project/03-split-and-baselines.md', group: 'پروژه‌ی واقعی' },
  { src: 'project/04-threshold-and-calibration.md', group: 'پروژه‌ی واقعی' },
  { src: 'project/05-errors-and-drift.md', group: 'پروژه‌ی واقعی' },
  { src: 'project/06-package-and-serve.md', group: 'پروژه‌ی واقعی' },
  { src: 'project/07-promotion-and-monitoring.md', group: 'پروژه‌ی واقعی' },
  { src: '12-glossary.md', group: 'مرجع' },
].map((p) => ({ ...p, out: p.out ?? p.src.replace(/\.md$/, '.html') }));
const OUT_OF = new Map(PAGES.map((p) => [p.src, p.out]));

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const stripTags = (s) => s.replace(/<[^>]+>/g, '');

const md = new MarkdownIt({
  html: true,
  linkify: false,
  typographer: false,
  highlight(code, lang) {
    if (lang === 'mermaid') return `<pre class="mermaid">${esc(code)}</pre>`;
    const language = { ts: 'typescript', js: 'javascript', text: 'plaintext' }[lang] ?? lang;
    const body =
      language && hljs.getLanguage(language)
        ? hljs.highlight(code, { language, ignoreIllegals: true }).value
        : esc(code);
    const label = lang && lang !== 'text' ? `<span class="lang">${esc(lang)}</span>` : '';
    return `<pre class="code" dir="ltr">${label}<button class="copy" type="button" aria-label="کپی کد">کپی</button><code class="hljs">${body}</code></pre>`;
  },
});

// Headings: GitHub-compatible ids (the Markdown links were written against GitHub's renderer).
let slugger = new GithubSlugger();
let headings = [];
md.core.ruler.push('heading_ids', (state) => {
  const tokens = state.tokens;
  for (let i = 0; i < tokens.length; i += 1) {
    if (tokens[i].type !== 'heading_open') continue;
    const text = tokens[i + 1].children.map((t) => (t.type === 'text' || t.type === 'code_inline' ? t.content : '')).join('');
    const id = slugger.slug(stripTags(text));
    tokens[i].attrSet('id', id);
    const level = Number(tokens[i].tag.slice(1));
    if (level === 2 || level === 3) headings.push({ level, id, text: stripTags(text) });
  }
});

// Links: chapter .md -> .html; repository files -> GitHub; external links open in a new tab.
function rewriteHref(href, fromSrc) {
  if (/^(https?:|mailto:|#)/.test(href)) return href;
  const [path, hash] = href.split('#');
  const target = posix.normalize(posix.join(posix.dirname(fromSrc), path));
  if (OUT_OF.has(target)) {
    const rel = posix.relative(posix.dirname(OUT_OF.get(fromSrc)), OUT_OF.get(target)) || posix.basename(OUT_OF.get(target));
    return rel + (hash ? `#${hash}` : '');
  }
  if (target.startsWith('figures/')) return posix.relative(posix.dirname(OUT_OF.get(fromSrc)), target);
  return REPO + target + (hash ? `#${hash}` : '');
}
let currentSrc = '';
md.renderer.rules.link_open = (tokens, idx, options, env, self) => {
  const href = tokens[idx].attrGet('href') ?? '';
  let next = rewriteHref(href, currentSrc);
  // Links to Yaadestan inside the text are tagged too (see `yd` below).
  if (/^https:\/\/yaadestan\.com/.test(next)) next = yd(next.slice('https://yaadestan.com'.length) || '/', 'content', pageKey(currentSrc));
  tokens[idx].attrSet('href', next);
  if (/^https?:/.test(next) && !next.startsWith(REPO)) {
    tokens[idx].attrSet('target', '_blank');
    tokens[idx].attrSet('rel', 'noopener');
  }
  if (href.includes('12-glossary.md#term-')) tokens[idx].attrJoin('class', 'term');
  return self.renderToken(tokens, idx, options);
};
md.renderer.rules.image = (tokens, idx) => {
  const t = tokens[idx];
  const src = rewriteHref(t.attrGet('src') ?? '', currentSrc);
  return `<img src="${esc(src)}" alt="${esc(t.content)}" loading="lazy">`;
};
// Tables scroll inside their own box on narrow screens.
md.renderer.rules.table_open = () => '<div class="table-wrap"><table>';
md.renderer.rules.table_close = () => '</table></div>';

function descriptionOf(html) {
  const paras = html.match(/<p>([\s\S]*?)<\/p>/g) ?? [];
  for (const para of paras) {
    const t = stripTags(para).replace(/\s+/g, ' ').trim();
    if (t.length > 60) return t.length > 158 ? `${t.slice(0, 155).trim()}…` : t;
  }
  return 'آموزش یادگیری ماشین سبک از صفر تا صد به فارسی، با پروژه‌ی واقعی و داده‌های فارسی';
}
function titleOf(text) {
  const m = text.match(/^#\s+(.+)$/m);
  return m ? stripTags(m[1]).trim() : 'آموزش';
}

const pages = PAGES.map((p) => ({ ...p, text: readFileSync(join(ROOT, p.src), 'utf8') }));
for (const p of pages) p.title = titleOf(p.text);

function sidebar(current) {
  const base = posix.dirname(current.out);
  let html = '';
  let group = '';
  for (const p of pages) {
    if (p.group !== group) {
      if (group) html += '</ul>';
      group = p.group;
      html += `<p class="nav-group">${esc(group)}</p><ul>`;
    }
    const href = posix.relative(base, p.out) || posix.basename(p.out);
    const cls = p === current ? ' class="active" aria-current="page"' : '';
    html += `<li><a href="${href}"${cls}>${esc(p.title)}</a></li>`;
  }
  return `${html}</ul>`;
}


// Yaadestan (the course's home) — related courses and articles, shown at the end of each page.
const YD = 'https://yaadestan.com';
const SITE_URL = 'https://yaadestan.github.io/light-ml-tutorial/';
// Backlinks to Yaadestan point at its exact canonical URLs (https://yaadestan.com + path, no
// trailing slash, no query string) and are plain followed links (rel="noopener" only: no
// nofollow, no noreferrer), so search engines credit them in full and Yaadestan's analytics
// still sees this site as the referrer. `place` and `page` document where a link sits.
// eslint-disable-next-line no-unused-vars
const yd = (path, place, page) => (path === '/' ? `${YD}/` : `${YD}${path.replace(/\/$/, '')}`);
const pageKey = (src) => src.replace(/\.md$/, '').replace('/', '-');
const C = {
  sarnakh: ['course', 'sarnakh', 'سرنخ', 'برنامه‌نویسی پایتون برای هوش مصنوعی، از اولین خط'],
  risheh: ['course', 'risheh', 'ریشه', 'ریاضی از چهار عمل تا هوش مصنوعی'],
  avand: ['course', 'avand', 'آوند', 'داده: SQL، مدل‌سازی و تحلیل برای تصمیم'],
  bonyad: ['course', 'bonyad', 'بنیاد', 'الگوریتم، ساختار داده و پیچیدگی'],
  zharfa: ['course', 'zharfa', 'ژرفا', 'یادگیری عمیق با PyTorch و transformer'],
  darbast: ['course', 'darbast', 'داربست', 'مهندسی سامانه‌های هوش مصنوعی: تست، استقرار، پایش'],
  hamhoosh: ['course', 'hamhoosh', 'هم‌هوش', 'هوش مصنوعی بدون دیوار ریاضی و برنامه‌نویسی'],
  mlExplained: ['blog', 'machine-learning-explained', 'یادگیری ماشین چیست؟', 'وقتی به‌جای نوشتن قاعده، مثال نشان می‌دهیم'],
  roadmap: ['blog', 'ai-learning-roadmap-teens', 'هوش مصنوعی را از کجا شروع کنیم؟', 'نقشه‌ی راه واقع‌بینانه'],
  token: ['blog', 'what-is-a-token', 'توکن چیست؟', 'و چرا فارسی برای مدل‌های زبانی گران‌تر است'],
  hallucination: ['blog', 'ai-hallucination', 'توهم در هوش مصنوعی', 'چرا مدل با اطمینان اشتباه می‌گوید'],
  llms: ['blog', 'how-llms-work', 'مدل‌های زبانی چطور کار می‌کنند؟', 'بدون ریاضی'],
  ownData: ['blog', 'model-on-your-own-data', 'مدل روی سندهای خودت', 'چطور مدل از روی سندهای تو جواب بدهد'],
  fn: ['blog', 'what-is-a-function-math', 'تابع چیست؟', 'ماشینی که ورودی می‌گیرد و خروجی می‌دهد'],
  slope: ['blog', 'slope-of-a-line', 'شیب چیست؟', 'عددی که تندی هر تغییر را می‌گوید'],
  extrema: ['blog', 'max-min-of-a-function', 'بیشینه و کمینه چیست؟', 'قله و دره‌ی یک تابع'],
  percent: ['blog', 'percent-traps', 'دام‌های درصد', 'چرا ۲۰٪ کم و ۲۰٪ زیاد به جای اول برنمی‌گردد'],
  rereading: ['blog', 'why-rereading-doesnt-work', 'چرا دوباره‌خواندن کار نمی‌کند', 'و به‌جایش چه کنیم'],
};
const RELATED = {
  'README.md': ['mlExplained', 'sarnakh', 'risheh', 'darbast'],
  '00-introduction.md': ['mlExplained', 'roadmap', 'hamhoosh', 'rereading'],
  '00-setup.md': ['sarnakh', 'mlExplained', 'token'],
  '00a-python-for-data.md': ['sarnakh', 'bonyad', 'avand'],
  '01-stats-ml-fundamentals.md': ['risheh', 'fn', 'slope', 'extrema'],
  '02-text-classification.md': ['token', 'mlExplained', 'zharfa'],
  '03-fuzzy-matching.md': ['bonyad', 'avand', 'token'],
  '04-anomaly-detection.md': ['risheh', 'avand', 'percent'],
  '05-forecasting.md': ['risheh', 'avand', 'slope'],
  '06-recurring-events.md': ['avand', 'risheh'],
  '07-quantile-suggestions.md': ['risheh', 'percent', 'avand'],
  '08-calibration.md': ['hallucination', 'risheh', 'llms'],
  '09-model-lifecycle.md': ['darbast', 'avand', 'ownData'],
  '10-capstone.md': ['darbast', 'zharfa'],
  '11-what-next.md': ['zharfa', 'darbast', 'llms', 'ownData'],
  '12-glossary.md': ['hamhoosh', 'mlExplained', 'llms'],
};
for (const p of PAGES) if (p.src.startsWith('project/')) RELATED[p.src] = ['darbast', 'avand', 'hallucination'];
function featureHtml(src) {
  const page = pageKey(src);
  if (src === 'README.md') {
    const step = (k, label) => {
      const [, slug, title, note] = C[k];
      return `<a class="path-step" href="${yd(`/courses/${slug}`, 'path', page)}" target="_blank" rel="noopener"><span>${label}</span><strong>${esc(title)}</strong><small>${esc(note)}</small></a>`;
    };
    return `<aside class="path" aria-label="مسیر یادگیری"><p class="path-title">جای این آموزش در مسیر یادگیری یادستان</p><div class="path-row">${step('sarnakh', 'پیش از این')}${step('risheh', 'پیش از این')}<span class="path-step here"><span>همین آموزش</span><strong>مدل‌های سبک</strong><small>از داده تا سرویس واقعی</small></span>${step('darbast', 'بعد از این')}${step('zharfa', 'بعد از این')}</div></aside>`;
  }
  const key = (RELATED[src] ?? []).find((k) => C[k][0] === 'course');
  if (!key) return '';
  const [, slug, title, note] = C[key];
  return `<aside class="feature"><span class="feature-badge">یادستان</span><p>برای این فصل، دوره‌ی <a href="${yd(`/courses/${slug}`, 'feature', page)}" target="_blank" rel="noopener"><strong>${esc(title)}</strong></a> را هم ببین: ${esc(note)}.</p></aside>`;
}
function relatedHtml(src) {
  const items = (RELATED[src] ?? []).map((k) => C[k]);
  if (!items.length) return '';
  const cards = items
    .map(([type, slug, title, note]) => {
      const href = yd(type === 'course' ? `/courses/${slug}` : `/blog/${slug}`, 'related', pageKey(src));
      const kind = type === 'course' ? 'دوره' : 'مقاله';
      return `<a class="rel rel-${type}" href="${href}" target="_blank" rel="noopener"><span class="rel-kind">${kind}</span><strong>${esc(title)}</strong><span class="rel-note">${esc(note)}</span></a>`;
    })
    .join('');
  return `<section class="related" aria-label="ادامه‌ی یادگیری در یادستان"><p class="related-title">ادامه‌ی یادگیری در <a href="${yd('/', 'related-title', pageKey(src))}" target="_blank" rel="noopener">یادستان</a></p><div class="rel-grid">${cards}</div></section>`;
}

const TEMPLATE = readFileSync(join(SITE, 'template.html'), 'utf8');
rmSync(OUT, { recursive: true, force: true });
mkdirSync(join(OUT, 'assets'), { recursive: true });

for (const [i, p] of pages.entries()) {
  slugger = new GithubSlugger();
  headings = [];
  currentSrc = p.src;
  const rendered = md.render(p.text);
  // The featured block goes right before the first section heading, after the page's introduction.
  const at = rendered.indexOf('<h2');
  const body = at < 0 ? rendered : rendered.slice(0, at) + featureHtml(p.src) + rendered.slice(at);
  const base = posix.dirname(p.out);
  const up = base === '.' ? '' : '../';
  const link = (q) => (q ? `<a class="pager-${q === pages[i - 1] ? 'prev' : 'next'}" href="${posix.relative(base, q.out) || posix.basename(q.out)}"><span>${q === pages[i - 1] ? 'قبلی' : 'بعدی'}</span>${esc(q.title)}</a>` : '<span></span>');
  const toc = headings
    .filter((h) => h.level === 2 || h.level === 3)
    .map((h) => `<li class="l${h.level}"><a href="#${h.id}">${esc(h.text)}</a></li>`)
    .join('');
  const url = SITE_URL + (p.out === 'index.html' ? '' : p.out);
  const description = descriptionOf(rendered);
  const ld = {
    '@context': 'https://schema.org',
    '@type': p.out === 'index.html' ? 'Course' : 'LearningResource',
    name: p.title,
    description,
    inLanguage: 'fa',
    url,
    isAccessibleForFree: true,
    provider: { '@type': 'Organization', name: 'یادستان', url: YD },
    ...(p.out === 'index.html' ? {} : { isPartOf: { '@type': 'Course', name: pages[0].title, url: SITE_URL } }),
  };
  const head = [
    `<meta name="description" content="${esc(description)}">`,
    `<link rel="canonical" href="${url}">`,
    `<meta property="og:type" content="${p.out === 'index.html' ? 'website' : 'article'}">`,
    `<meta property="og:locale" content="fa_IR">`,
    `<meta property="og:site_name" content="یادستان">`,
    `<meta property="og:title" content="${esc(p.title)}">`,
    `<meta property="og:description" content="${esc(description)}">`,
    `<meta property="og:url" content="${url}">`,
    `<meta name="twitter:card" content="summary">`,
    `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\u003c')}</script>`,
  ].join('\n');
  const html = TEMPLATE.replaceAll('{{title}}', () => esc(p.title))
    .replace('{{head}}', () => head)
    .replaceAll('{{root}}', up)
    .replace('{{sidebar}}', () => sidebar(p))
    .replace('{{toc}}', () => toc ? `<p class="toc-title">در این صفحه</p><ul>${toc}</ul>` : '')
    .replace('{{content}}', () => body)
    .replace('{{related}}', () => relatedHtml(p.src))
    .replace('{{pager}}', () => link(pages[i - 1]) + link(pages[i + 1]))
    .replace('{{source}}', REPO + p.src)
    .replace(/\{\{yd:([^|}]*)\|([^}]*)\}\}/g, (_, path, place) => yd(path, place, pageKey(p.src)))
    .replace('{{mermaid}}', () => p.text.includes('```mermaid') ? `<script src="${up}assets/mermaid.min.js"></script><script>mermaid.initialize({startOnLoad:true,theme:document.documentElement.dataset.theme==='dark'?'dark':'default'});</script>` : '');
  const file = join(OUT, p.out);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, html);
}

// Assets: styles, script, fonts (bundled, no third-party requests), figures, mermaid.
cpSync(join(SITE, 'style.css'), join(OUT, 'assets', 'style.css'));
cpSync(join(SITE, 'site.js'), join(OUT, 'assets', 'site.js'));
const fonts = join(SITE, 'node_modules', '@fontsource', 'vazirmatn', 'files');
for (const f of ['arabic-400', 'arabic-700', 'latin-400', 'latin-700'])
  cpSync(join(fonts, `vazirmatn-${f}-normal.woff2`), join(OUT, 'assets', `vazirmatn-${f}.woff2`));
cpSync(join(SITE, 'node_modules', 'mermaid', 'dist', 'mermaid.min.js'), join(OUT, 'assets', 'mermaid.min.js'));
if (existsSync(join(ROOT, 'figures'))) cpSync(join(ROOT, 'figures'), join(OUT, 'figures'), { recursive: true });
writeFileSync(join(OUT, '.nojekyll'), '');
const today = new Date().toISOString().slice(0, 10);
writeFileSync(
  join(OUT, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${pages
    .map((p) => `  <url><loc>${SITE_URL}${p.out === 'index.html' ? '' : p.out}</loc><lastmod>${today}</lastmod></url>`)
    .join('\n')}\n</urlset>\n`,
);
writeFileSync(join(OUT, 'robots.txt'), `User-agent: *\nAllow: /\nSitemap: ${SITE_URL}sitemap.xml\n`);
console.log(`built ${pages.length} pages into ${relative(ROOT, OUT)}/`);
