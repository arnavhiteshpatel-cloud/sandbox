# Data Acquisition Team 1: Epics and Purāṇas (sacred-texts.com)

Date: 2026-12-04. Module: `ananta/ingest/sacred_epics.py`, which is disabled and writes nothing.

## Result

Nothing was ingested: no editions, no passages, no words. I stopped before crawling. The planned source
cannot be used legitimately right now.

| Target | Edition id (planned) | Ingested | Completeness | Validated |
|---|---|---|---|---|
| Mahābhārata, Ganguli 1883–1896 | `mahabharata.en.ganguli` | no | n/a | n/a |
| Rāmāyaṇa, Griffith 1870–1874 | `ramayana-valmiki.en.griffith` | no | n/a | n/a |
| Viṣṇu Purāṇa, Wilson 1840 | `vishnu-purana.en.wilson` | no | n/a | n/a |
| Garuḍa Purāṇa, Wood & Subrahmanyam 1911 | `garuda-purana.en.wood-subrahmanyam` | no | n/a | n/a |
| Devī Bhāgavatam, Vijñānānanda 1921–22 | `devi-bhagavata-purana.en.vijnanananda` | no | n/a | n/a |
| Other (Harivaṃśa, Kathāsaritsāgara, Hitopadeśa, Pañcatantra, Vikram & the Vampire) | — | no | n/a | n/a |

I made no corpus files, so nothing in `corpus/` is half-written or unvalidated.

## Why: sacred-texts.com blocks automated access and its terms forbid scraping

Checked with the project's honest client identity (`AnantaLibrary/0.1 ...`), with requests spaced several
seconds apart:

1. **robots.txt allows crawling**: `User-agent: *` / `Allow: /`, with only `/signup` and `/login` disallowed.
2. **But every content page answers with a Cloudflare bot challenge**: HTTP 403, `cf-mitigated: challenge`,
   "Just a moment..." interstitial. This was the same for `/hin/maha/index.htm`, `/hin/m05/m05033.htm`,
   `/hin/index.htm`, `/sitemap.xml`, `/downloads` and `/copyrights`. Only the CDN-cached home page and `/terms`
   answer 200. `www.` and `http://` redirect to the same challenged URL.
3. **The site has changed hands and been rebuilt.** It is now a SvelteKit app with ads, accounts and a
   paid "Get the drive" offline USB copy ($127). It is no longer J. B. Hare's static HTML. The page layout
   that the brief assumes (`/hin/m05/m05033.htm`, "Next/Previous" links, `p. 123` anchors) may no longer
   exist.
4. **The current Terms of Service forbid scraping.** From https://sacred-texts.com/terms §4 "Acceptable Use":
   > "You agree not to … interfere with, overload, scrape, or attempt to gain unauthorised access to the
   > service outside its documented interfaces."

   No documented bulk or API interface exists.

Getting past the challenge (spoofing a browser user agent, a headless browser, solving the JS challenge)
would get around the operator's access control and break its terms. `fetch.get` correctly raised on the 403,
so no challenge page went into `raw/`. Robots permission does not override explicit terms.

Side observation: `raw/sacred-texts.com/index` (the new home page, written 00:49:39 UTC) was **not**
written by this team. I fetched only through `fetch.get` (which raised) and through curl into a scratch
directory. Another process seems to be hitting sacred-texts.com too, so other teams may need the same
warning.

## The texts themselves are public domain and available elsewhere (not used, needs a decision)

These are bibliographic facts about the printed books. I checked them only through Internet Archive
metadata, using its documented `advancedsearch` / `metadata` APIs through `fetch.get`. I downloaded no
text files.

| Work | Public-domain basis | Candidate source found | Quality |
|---|---|---|---|
| Mahābhārata, Ganguli (Bharata Press, Calcutta, 1883–1896) | published before 1929 | archive.org `TheMahabharataOfKrishna-dwaipayanaVyasa`: EPUB of the **sacred-texts/Distributed Proofreaders e-text** ("Scanned at sacred-texts.com, 2003 … proofing and formatting … by J. B. Hare. This text is in the public domain. These files may be used for any non-commercial purpose, provided this notice of attribution is left intact."), PD mark. Also Project Gutenberg's edition of the same e-text (site **down for maintenance** when checked, so ebook numbers not verified). Original scans: `mahabharataofkri03royp`, `…06royp`, `…09royp` etc. | proofread e-text, best option |
| Rāmāyaṇa, Griffith (Trübner/Lazarus, 1870–1874, 5 vols) | before 1929 | archive.org scans: `india.history.resource.71445` (vol. I), `…72966` (II), `…72963` (V), DLI copies. Project Gutenberg has a proofread e-text (not verified, site down). | Gutenberg proofread; IA scans are OCR only |
| Viṣṇu Purāṇa, Wilson | 1840 (and Hall's 1864–1877 edition) | archive.org: Hall-edition volumes `dli.csl.6409`, `india.history.resource.77336/77963/70635/70624`, `vishupuraasyste01hallgoog`. The 1840 one-volume edition (the one sacred-texts used) did not show up in the first results. | OCR only; Hall's edition has extra notes and is a different witness |
| Garuḍa Purāṇa, Wood & Subrahmanyam (SBH vol. 9, Panini Office, Allahabad, 1911) | 1911 | archive.org `in.ernet.dli.2015.45762` (DLI scan, `dc.rights: In Public Domain`, 200 pp.) | DLI OCR, usually noisy |
| Devī Bhāgavatam, Vijñānānanda (SBH vol. 26, Panini Office, 1921–1923) | before 1929 | archive.org `f1srimaddevibhag02vijnuoft` (pt. 2 fasc. 1, 1922, U. Toronto scan). Other parts not yet located. | OCR only |

**Do not use** archive.org `mahabharata-book-1` … `mahabharata-books-fourteen-eighteen` (uploader nicestep).
Their description says the text was **modernised** ("replacing words like 'seemeth' with 'seems'"), so it is
not the source text. Also avoid `mahatxt_202008`, a ZIP with unknown provenance and no license data.

## Recommended next step (needs the lead's or user's decision)

1. **Ganguli and Griffith**: ingest from Project Gutenberg once it is back up, through a PG mirror or the
   `/cache/epub/<n>/` files, which PG provides for automated download. Use source_id `gutenberg`. The text is
   the same proofread e-text that sacred-texts published, and its attribution notice (Hare/DP) must be
   kept. The archive.org EPUB above is a fallback. The planned ids, ref systems and path/note conventions in
   `sacred_epics.TARGETS` and in the brief carry over unchanged.
2. **Wilson, Garuḍa, Devī Bhāgavatam**: only OCR of page scans is available. Ingesting them is an
   OCR-cleanup project: record damage in `extra.quality`, `completeness: "partial"` until proofread, and do
   not fix text silently. Plan it separately.
3. **Wayback Machine copies of sacred-texts pages**: technically reachable, but this would deliberately work
   around the current operator's stated no-scraping terms. Not recommended unless the user explicitly
   decides so.
4. Alternatively, the user could buy the official offline drive and point an ingester at the local files,
   if its license allows. The format is unknown.

## Not assessed (blocked before reaching them)

Harivaṃśa, Mārkaṇḍeya, Bhāgavata selections, Kathāsaritsāgara (Tawney), Hitopadeśa, Pañcatantra (Ryder
1925; published in the US in 1925, PD since 2021), Vikram and the Vampire (Burton 1870). I could not verify
whether these are present on sacred-texts, so I make no copyright or completeness claims about them.

## Notes for the shared fetch module (not changed)

* `fetch.allowed()` treats any non-200 robots.txt as "allow all". RFC 9309 says a 5xx robots response should
  be treated as **disallow all**. Project Gutenberg's robots.txt was answering 503 (maintenance) during this
  check, and `allowed()` returned True.
* `fetch.get` cannot tell a Cloudflare/anti-bot challenge from an ordinary 403 and retries nothing in that
  case. That is fine, but a clear `PermissionError("bot challenge")` when `cf-mitigated: challenge` is
  present would make this failure obvious to every team.
* Robots allowance does not equal terms-of-service permission. A per-source ToS note in
  `catalog/sources.json` would help.
