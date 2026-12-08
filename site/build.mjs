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
  const next = rewriteHref(href, currentSrc);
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

const TEMPLATE = readFileSync(join(SITE, 'template.html'), 'utf8');
rmSync(OUT, { recursive: true, force: true });
mkdirSync(join(OUT, 'assets'), { recursive: true });

for (const [i, p] of pages.entries()) {
  slugger = new GithubSlugger();
  headings = [];
  currentSrc = p.src;
  const body = md.render(p.text);
  const base = posix.dirname(p.out);
  const up = base === '.' ? '' : '../';
  const link = (q) => (q ? `<a class="pager-${q === pages[i - 1] ? 'prev' : 'next'}" href="${posix.relative(base, q.out) || posix.basename(q.out)}"><span>${q === pages[i - 1] ? 'قبلی' : 'بعدی'}</span>${esc(q.title)}</a>` : '<span></span>');
  const toc = headings
    .filter((h) => h.level === 2 || h.level === 3)
    .map((h) => `<li class="l${h.level}"><a href="#${h.id}">${esc(h.text)}</a></li>`)
    .join('');
  const html = TEMPLATE.replaceAll('{{title}}', esc(p.title))
    .replaceAll('{{root}}', up)
    .replace('{{sidebar}}', sidebar(p))
    .replace('{{toc}}', toc ? `<p class="toc-title">در این صفحه</p><ul>${toc}</ul>` : '')
    .replace('{{content}}', body)
    .replace('{{pager}}', link(pages[i - 1]) + link(pages[i + 1]))
    .replace('{{source}}', REPO + p.src)
    .replace('{{mermaid}}', p.text.includes('```mermaid') ? `<script src="${up}assets/mermaid.min.js"></script><script>mermaid.initialize({startOnLoad:true,theme:document.documentElement.dataset.theme==='dark'?'dark':'default'});</script>` : '');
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
console.log(`built ${pages.length} pages into ${relative(ROOT, OUT)}/`);
