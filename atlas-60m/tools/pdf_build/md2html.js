// Usage: node md2html.js <in.json> <out.json> : converts [{key, md}] -> [{key, html}]
const fs = require('fs');
const md = require('markdown-it')({ html: false, linkify: true, typographer: false, breaks: false });
const [inp, out] = process.argv.slice(2);
const items = JSON.parse(fs.readFileSync(inp, 'utf8'));
fs.writeFileSync(out, JSON.stringify(items.map(i => ({ key: i.key, html: md.render(i.md) }))));
