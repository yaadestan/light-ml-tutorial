// Builds the course as a static HTML site in ../docs (servable by GitHub Pages from /docs).
// Usage: cd site && npm install && npm run build
// The Markdown files stay the single source; this script only renders them. Links between
// chapters become .html links, links to code/ and datasets/ point to the files on GitHub,
// headings get GitHub-compatible ids so every existing #anchor keeps working.
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, posix, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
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
  { src: '00b-helpers-and-files.md', group: 'شروع' },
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
// Inline code with Persian letters. If its first letter is Persian (e.g. `عالی.`) it is a Persian sample:
// right to left, body font. Otherwise it is code with Persian words inside (e.g. `np.where(شرط, الف, ب)`):
// it stays left to right and each Persian run is isolated, so it cannot pull the brackets around it.
const FA_RUN = /[؀-ۿ‌]+(?:[ _‌]+[؀-ۿ]+)*/g;
const FIRST_STRONG = /[A-Za-z؀-ۿ]/;
md.renderer.rules.code_inline = (tokens, idx) => {
  const text = tokens[idx].content;
  const first = text.match(FIRST_STRONG)?.[0];
  if (!first || !/[؀-ۿ]/.test(text)) return `<code>${md.utils.escapeHtml(text)}</code>`;
  if (/[؀-ۿ]/.test(first)) return `<code class="fa">${md.utils.escapeHtml(text)}</code>`;
  return `<code>${md.utils.escapeHtml(text).replace(FA_RUN, (run) => `<bdi>${run}</bdi>`)}</code>`;
};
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
    html += `<li><a href="${href}" data-page="${p.out}"${cls}>${esc(p.title)}</a></li>`;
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


// Yaadestan catalogue (exported from Yaadestan's content snapshot; refresh it when its courses change).
const YCAT = JSON.parse(readFileSync(join(SITE, 'yaadestan.json'), 'utf8'));

// "More on this topic": a section whose heading matches a rule gets one link, at its end, to the
// Yaadestan lesson on the same subject. Rules are tried in order; a lesson is linked once per page.
const TOPICS = [
  [/leakage|نشت/i, 'sarnakh/t3-s04-split-leakage'],
  [/baseline|خط پایه/i, 'sarnakh/t3-s03-baseline'],
  [/pipeline/i, 'sarnakh/t3-s07-pipeline'],
  [/imbalance|class weight|توازن/i, 'darbast/t2-s07-sampling-balance'],
  [/drift|رانش/i, 'darbast/t5-s02-drift'],
  [/پایش|monitor/i, 'darbast/t5-s01-what-to-watch'],
  [/registry|رجیستری|نسخه|version/i, 'darbast/t3-s06-model-registry'],
  [/promotion|rollback|shadow|canary|استقرار|deploy|ارتقا/i, 'darbast/t4-s09-project-deploy'],
  [/حریم|privacy|pseudonym/i, 'darbast/t2-s08-privacy-in-pipeline'],
  [/offline|آفلاین/i, 'darbast/t3-s07-offline-online-gap'],
  [/تست|golden/i, 'darbast/t1-s03-testing-ml'],
  [/latency|سرعت|profil/i, 'darbast/t1-s06-profiling'],
  [/blocking|پیچیدگی|big-o/i, 'bonyad/t1-s07-big-o'],
  [/onnx|serve|سرویس/i, 'zharfa/t6-s05-serving'],
  [/fine-tun|ترنسفورمر|transformer/i, 'zharfa/t4-s08-finetune-text'],
  [/embedding/i, 'sarnakh/t4-s05-embeddings'],
  [/llm|مدل زبانی|مدل‌های بزرگ/i, 'zharfa/t5-s01-llm-api'],
  [/n-gram|توکن|token|نرمال|normaliz|متن فارسی/i, 'sarnakh/t2-s09-persian-text'],
  [/کثیف|messy|clean|تمیز|گمشده|missing/i, 'sarnakh/t2-s05-dirty-data'],
  [/eda|اکتشاف/i, 'sarnakh/t2-s08-eda'],
  [/درخت|tree|boosting|forest|جنگل/i, 'sarnakh/t3-s10-trees'],
  [/tuning|hyperparameter|cross-valid|اعتبارسنجی/i, 'sarnakh/t3-s09-tuning'],
  [/طبقه‌بندی|classif/i, 'sarnakh/t3-s05-classification'],
  [/شرطی|bayes|بیز/i, 'risheh/t6-s04-conditional'],
  [/sigmoid|احتمال|probab|calibrat|کالیبر/i, 'risheh/t6-s02-probability'],
  [/median|میانه|میانگین|mad|z-score|پراکندگی|انحراف/i, 'risheh/t6-s06-center-spread'],
  [/percentile|quantile|صدک|توزیع|distribution|بازه/i, 'risheh/t6-s07-distributions'],
  [/sampling|نمونه‌گیری|bootstrap/i, 'risheh/t6-s08-sampling-lies'],
  [/لگاریتم|log-loss|log /i, 'risheh/t4-s08-log'],
  [/numpy/i, 'sarnakh/t2-s01-numpy'],
  [/vector|بردار|cosine|کسینوس|tf-idf|sparse|ماتریس|matrix/i, 'risheh/t7-s01-vector'],
  [/gradient|گرادیان|مشتق|sgd/i, 'risheh/t8-s03-derivative'],
  [/rolling|متحرک|window|پنجره/i, 'avand/t2-s08-window-frames'],
  [/join|ادغام|merge/i, 'avand/t3-s01-inner-join'],
  [/rule|قاعده/i, 'sarnakh/t3-s01-what-is-ml'],
];
const MAX_TOPIC_LINKS = 5;

function topicLink(key, page) {
  const lesson = YCAT.lessons[key];
  const course = YCAT.courses[key.split('/')[0]];
  if (!lesson || !course) return '';
  const free = lesson.free ? '<span class="more-free">رایگان</span>' : '';
  return `<p class="more"><span class="more-label">بیشتر درباره‌ی این موضوع</span><a href="${yd(lesson.path, 'topic', page)}" target="_blank" rel="noopener">${esc(lesson.title)}</a><span class="more-course">از دوره‌ی ${esc(course.title)}</span>${free}</p>`;
}

function adHtml(slug, page) {
  const c = YCAT.courses[slug];
  if (!c) return '';
  const pitch = c.pitch.split(/(?<=[.!؟])\s/)[0];
  const free = c.firstFree
    ? `<a class="ad-free" href="${yd(c.firstFree.path, 'ad-free', page)}" target="_blank" rel="noopener">درس رایگان: ${esc(c.firstFree.title)}</a>`
    : '';
  return `<aside class="ad" aria-label="معرفی دوره‌ی یادستان"><div class="ad-body"><span class="ad-kicker">خودآموز یادستان · ${c.lessons} درس${c.free ? ` · ${c.free} درس رایگان` : ''}</span><p class="ad-title">${esc(c.full)}</p><p class="ad-pitch">${esc(pitch)}</p><div class="ad-actions"><a class="ad-cta" href="${yd(`/courses/${slug}`, 'ad', page)}" target="_blank" rel="noopener">دیدن دوره</a>${free}</div></div></aside>`;
}

// Fixed corner promo: an animated card that cycles through the courses closest to the page
// (site.js rotates the slides; without JavaScript only the first one shows). The animated mark is
// Yaadestan's brand mark, inlined so the card costs no extra request.
const PROMO_ORDER = ['sarnakh', 'risheh', 'hamhoosh', 'darbast', 'zharfa'];
const MARK = '<svg class="promo-mark" viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="ys-mark" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00bcd4"/><stop offset="1" stop-color="#00796B"/></linearGradient></defs><rect width="64" height="64" rx="14" fill="url(#ys-mark)"/><path class="pm-path" d="M16 47L32 33L48 19" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity=".66"/><circle class="pm-n1" cx="16" cy="47" r="5.5" fill="#fff"/><circle class="pm-n2" cx="32" cy="33" r="5.5" fill="#fff"/><circle class="pm-n3" cx="48" cy="19" r="7" fill="#fff"/></svg>';

function promoHtml(src) {
  const page = pageKey(src);
  const near = (RELATED[src] ?? []).filter((k) => C[k][0] === 'course').map((k) => C[k][1]);
  const slugs = [...new Set([...near, ...PROMO_ORDER])].filter((s) => YCAT.courses[s]).slice(0, 5);
  const slides = slugs
    .map((s, n) => {
      const c = YCAT.courses[s];
      const line = c.full.split(' — ')[1] ?? c.full;
      return `<a class="promo-slide${n ? '' : ' on'}" href="${yd(`/courses/${s}`, 'promo', page)}" target="_blank" rel="noopener"${n ? ' aria-hidden="true" tabindex="-1"' : ''}><span class="promo-kicker">${c.free} درس رایگان · ${c.lessons} درس</span><strong>${esc(c.title)}</strong><span class="promo-line">${esc(line)}</span><span class="promo-cta">شروع رایگان</span></a>`;
    })
    .join('');
  return `<aside class="promo" hidden aria-label="دوره‌های یادستان"><div class="promo-head">${MARK}<span>خودآموزهای <b>یادستان</b></span><button class="promo-x" type="button" aria-label="بستن">×</button></div><div class="promo-slides">${slides}</div><div class="promo-dots" aria-hidden="true">${slugs.map((_, n) => `<i${n ? '' : ' class="on"'}></i>`).join('')}</div></aside>`;
}

// Adds the topic links and the mid-page course ads to a rendered page.
function enrich(html, src) {
  const page = pageKey(src);
  const heads = [...html.matchAll(/<h([23]) id="([^"]*)">([\s\S]*?)<\/h\1>/g)].map((m) => ({
    index: m.index,
    level: Number(m[1]),
    text: stripTags(m[3]),
  }));
  const inserts = []; // [position, html]
  const used = new Set();
  for (const [i, h] of heads.entries()) {
    if (used.size >= MAX_TOPIC_LINKS) break;
    const rule = TOPICS.find(([re, key]) => re.test(h.text) && !used.has(key));
    if (!rule) continue;
    const next = heads.slice(i + 1).find((n) => n.level <= Math.max(h.level, 3));
    const end = next ? next.index : html.lastIndexOf('</div>') >= 0 ? html.lastIndexOf('</div>') : html.length;
    used.add(rule[1]);
    inserts.push([end, topicLink(rule[1], page)]);
  }
  // Mid-page ads: before the h2 at about 45% and 80% of the page's sections.
  const h2s = heads.filter((h) => h.level === 2);
  const featured = (RELATED[src] ?? []).find((k) => C[k][0] === 'course');
  const adCourses = (RELATED[src] ?? []).filter((k) => C[k][0] === 'course' && k !== featured).map((k) => C[k][1]);
  for (const fallback of ['sarnakh', 'darbast', 'risheh']) if (adCourses.length < 2 && !adCourses.includes(fallback) && C[featured]?.[1] !== fallback) adCourses.push(fallback);
  const slots = h2s.length >= 5 ? [0.45, 0.8] : h2s.length >= 3 ? [0.6] : [];
  slots.forEach((f, n) => {
    const h = h2s[Math.min(h2s.length - 1, Math.max(1, Math.round(h2s.length * f)))];
    if (h && adCourses[n]) inserts.push([h.index, adHtml(adCourses[n], page)]);
  });
  inserts.sort((a, b) => b[0] - a[0]);
  for (const [at, block] of inserts) html = html.slice(0, at) + block + html.slice(at);
  return html;
}

const TEMPLATE = readFileSync(join(SITE, 'template.html'), 'utf8');
// Cache-busting version for style.css and site.js, so a deploy is seen at once, not after the CDN cache expires.
const V = createHash('sha256').update(readFileSync(join(SITE, 'style.css'))).update(readFileSync(join(SITE, 'site.js'))).digest('hex').slice(0, 10);
rmSync(OUT, { recursive: true, force: true });
mkdirSync(join(OUT, 'assets'), { recursive: true });

for (const [i, p] of pages.entries()) {
  slugger = new GithubSlugger();
  headings = [];
  currentSrc = p.src;
  const rendered = md.render(p.text);
  // The featured block goes right before the first section heading, after the page's introduction.
  const at = rendered.indexOf('<h2');
  const withFeature = at < 0 ? rendered : rendered.slice(0, at) + featureHtml(p.src) + rendered.slice(at);
  const body = enrich(withFeature, p.src);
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
    .replace('{{page}}', () => p.out)
    .replace('{{head}}', () => head)
    .replaceAll('{{root}}', up)
    .replaceAll('{{v}}', V)
    .replace('{{sidebar}}', () => sidebar(p))
    .replace('{{toc}}', () => toc ? `<p class="toc-title">در این صفحه</p><ul>${toc}</ul>` : '')
    .replace('{{content}}', () => body)
    .replace('{{related}}', () => relatedHtml(p.src))
    .replace('{{promo}}', () => promoHtml(p.src))
    .replace('{{pager}}', () => link(pages[i - 1]) + link(pages[i + 1]))
    .replace('{{source}}', REPO + p.src)
    .replace(/\{\{yd:([^|}]*)\|([^}]*)\}\}/g, (_, path, place) => yd(path, place, pageKey(p.src)))
    .replace('{{mermaid}}', () => p.text.includes('```mermaid') ? `<script src="${up}assets/mermaid.min.js"></script><script>mermaid.initialize({startOnLoad:false,theme:document.documentElement.dataset.theme==='dark'?'dark':'default'});mermaid.run({querySelector:'pre.mermaid'}).finally(function(){document.dispatchEvent(new Event('lmt:diagrams'))});</script>` : '');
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
