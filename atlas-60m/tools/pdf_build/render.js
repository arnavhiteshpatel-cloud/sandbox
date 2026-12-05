// Usage: node render.js <manifest.json> <outdir>
// manifest: [{key, title, part, html_body}] -> renders each to <outdir>/<key>.pdf
const fs = require('fs');
const path = require('path');
const { chromium } = require('/opt/node-tools/node_modules/playwright');

const CSS = `
@page { size: Letter; margin: 0.7in 0.65in 0.75in 0.65in; }
html { font-family: "DejaVu Serif", Georgia, serif; font-size: 9.6pt; line-height: 1.38; color: #1b1b1b; }
body { margin: 0; }
h1 { font-family: "DejaVu Sans", Helvetica, sans-serif; font-size: 18pt; color: #102a43; border-bottom: 2px solid #102a43; padding-bottom: 4px; margin: 0 0 12px; page-break-after: avoid; }
h2 { font-family: "DejaVu Sans", Helvetica, sans-serif; font-size: 13pt; color: #243b53; margin: 18px 0 6px; page-break-after: avoid; border-bottom: 1px solid #bcccdc; padding-bottom: 2px;}
h3 { font-family: "DejaVu Sans", Helvetica, sans-serif; font-size: 11pt; color: #334e68; margin: 14px 0 4px; page-break-after: avoid; }
h4, h5, h6 { font-family: "DejaVu Sans", Helvetica, sans-serif; font-size: 10pt; color: #486581; margin: 10px 0 4px; page-break-after: avoid; }
p { margin: 5px 0; orphans: 3; widows: 3; }
ul, ol { margin: 4px 0 6px; padding-left: 20px; }
li { margin: 1px 0; }
a { color: #0b5394; text-decoration: none; word-break: break-all; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.2pt; background: #f0f4f8; padding: 0 2px; border-radius: 2px; word-break: break-word; }
pre { background: #f0f4f8; border: 1px solid #d9e2ec; padding: 6px 8px; white-space: pre-wrap; word-break: break-word; font-size: 8pt; page-break-inside: auto; }
pre code { background: none; padding: 0; }
blockquote { border-left: 3px solid #9fb3c8; margin: 6px 0; padding: 2px 10px; color: #334e68; background: #f7f9fb; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 8pt; line-height: 1.25; page-break-inside: auto; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #243b53; color: #fff; font-family: "DejaVu Sans", Helvetica, sans-serif; font-weight: bold; text-align: left; padding: 3px 4px; border: 1px solid #243b53; }
td { padding: 2.5px 4px; border: 1px solid #d9e2ec; vertical-align: top; word-break: normal; overflow-wrap: break-word; hyphens: auto; }
th { word-break: normal; overflow-wrap: break-word; hyphens: auto; }
table.dense td:first-child { white-space: nowrap; }
tr:nth-child(even) td { background: #f7f9fb; }
table.dense { font-size: 6.6pt; }
table.dense td, table.dense th { padding: 1.5px 3px; }
hr { border: none; border-top: 1px solid #bcccdc; margin: 12px 0; }
.partlabel { font-family: "DejaVu Sans", sans-serif; font-size: 8pt; letter-spacing: 1px; text-transform: uppercase; color: #829ab1; margin-bottom: 2px; }
.note { font-size: 8.5pt; color: #486581; background: #f0f4f8; border: 1px solid #d9e2ec; padding: 6px 8px; margin: 6px 0 10px; }
/* cover */
.cover { height: 9.2in; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 30pt; border: none; margin-bottom: 4px; }
.cover .sub { font-family: "DejaVu Sans", sans-serif; font-size: 14pt; color: #334e68; margin-bottom: 28px; }
.cover table { font-size: 9pt; width: 85%; }
.part-page { height: 9.2in; display: flex; flex-direction: column; justify-content: center; }
.part-page h1 { font-size: 26pt; border: none; }
.part-page p { font-size: 11pt; color: #334e68; max-width: 6in; }
/* toc */
.toc { width: 100%; border: none; font-size: 9pt; }
.toc td { border: none; padding: 1.5px 2px; background: none !important; }
.toc td.pg { text-align: right; width: 0.6in; font-family: "DejaVu Sans Mono", monospace; }
.toc tr.part td { font-family: "DejaVu Sans", sans-serif; font-weight: bold; color: #102a43; padding-top: 9px; font-size: 10pt; border-bottom: 1px solid #bcccdc; }
.toc td.ind { padding-left: 16px; }
`;

function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

(async () => {
  const [manifestPath, outdir] = process.argv.slice(2);
  const items = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  const browser = await chromium.launch();
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  for (const it of items) {
    const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>${CSS}</style></head><body>${it.html_body}</body></html>`;
    await page.setContent(html, { waitUntil: 'load', timeout: 600000 });
    const footer = it.footer === false ? '<span></span>' :
      `<div style="width:100%;font-family:DejaVu Sans,sans-serif;font-size:7pt;color:#829ab1;padding:0 0.65in;display:flex;justify-content:space-between;">
         <span>Project Atlas — ${esc(it.part || '')}</span><span>${esc(it.title)}</span></div>`;
    await page.pdf({
      path: path.join(outdir, it.key + '.pdf'),
      format: 'Letter', printBackground: true,
      displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer,
      margin: { top: '0.7in', bottom: '0.75in', left: '0.65in', right: '0.65in' },
      timeout: 600000,
    });
    process.stdout.write(it.key + ' ');
  }
  await browser.close();
  console.log('\ndone');
})().catch(e => { console.error(e); process.exit(1); });
