# Sources and Licensing: Ananta scripture library

*Verified on 2026-12-04. Companion registry: `catalog/sources.json` (58 sources, same `source_id`s as below).*

Ananta is a private, personal-use, local app. It is non-commercial and not redistributed. This report records what each candidate source permits, based on the source's own licence and terms pages and its robots.txt. It then recommends what to ingest, in what order, and how to keep material with different rights apart. This is research, not legal advice. Any value that could not be verified is recorded as `unclear`.

---

## 1. Method

1. **Primary evidence only.** For each source I fetched the licence/terms/copyright page, the robots.txt and a sample data file, or for git sources the LICENSE file and per-file headers. Short key phrases are quoted with their URLs below and in `evidence_urls`.
   - Where a page could not be read, I say so.
   - The causes were a Cloudflare challenge, a Turnstile check, an HTTP 418 bot wall, a 403/503 or a connection failure.
   - In that case I fell back to search-engine snippets, and the quote is marked as a snippet. Otherwise the field is `unclear`.
2. **Polite, anonymous access.**
   - The User-Agent was a generic `Mozilla/5.0 (compatible; ananta-research-bot/0.1; personal non-commercial research)`. It carries no personal data or contact.
   - Requests to one host were serial, with at least 1.2 s between them. For muktabodha.org and muktalib7.com I used 30 s, honouring their `Crawl-delay: 30`.
   - GitHub sources were read via anonymous shallow, blobless `git clone` rather than the API. Hugging Face sources were read via dataset cards and the hub API.
3. **No registration, no login, no API-key applications, and nothing bypassed.**
   - Challenge pages were left alone.
   - The Wikimedia API was abandoned at the first HTTP 429.
   - The private Muktabodha data repository was not pursued.
4. **Interpretation rules used in the registry.**
   - A repository licence does not relicense third-party works inside it.
   - When two statements conflict, the more restrictive one governs.
   - Public-domain (PD) status is judged under US law, as Wikisource and Project Gutenberg do, with India (life+60) and UK/EU (life+70) noted separately in §6.
   - Field meanings in `sources.json`:
     - `personal_use`: may one person read, download and study it.
     - `local_indexing`: may we keep a private local copy and build a search/embedding index over it for that personal, non-commercial use.
     - `redistribution`: may copies be passed on (`conditions` = only under licence conditions such as NC/SA/header-intact).
     - `commercial_use`: is commercial use allowed.
5. **Rights classes** (`recommended_rights_class`):
   - `redistributable`: public domain or an open licence that permits redistribution (CC BY, CC BY-SA, Apache, PD). It may be shared, subject to attribution and share-alike.
   - `personal-use`: local indexing is allowed, but redistribution is limited (NC licences, "personal use" grants, "authorised copy only"). It is never exported.
   - `restricted`: rights are mixed or unclear, or the terms limit automation. Ingest only item by item after review, or after written permission.
   - `do-not-ingest`: explicit prohibition on scraping, bulk or AI use; modern copyrighted works; licence-laundered datasets; or compromised domains.

## 2. Summary table

The table is ordered by rights class, then by priority (1 = ingest first, 5 = do not or last).

| source_id | class | prio | licence (short) | personal use | local index | redistribute | commercial |
|---|---|---|---|---|---|---|---|
| `dcs-hellwig` | redistributable | 1 | CC BY 4.0 (dcs/data only) | yes | yes | conditions | yes |
| `project-gutenberg` | redistributable | 1 | US public domain + PG licence/trademark | yes | yes | conditions | yes |
| `sarit` | redistributable | 1 | CC BY-SA 4.0 / 3.0 per file (1 MIT) | yes | yes | conditions | yes |
| `wikisource` | redistributable | 1 | PD + CC BY-SA 4.0 / GFDL | yes | yes | yes | yes |
| `hf-itihasa` | redistributable | 2 | Apache-2.0 (M. N. Dutt text PD) | yes | yes | yes | yes |
| `karnataka-cc-kannada-classics` | redistributable | 2 | Creative Commons (variant unverified) | yes | yes | conditions | yes |
| `bombay-indology-mahabharata` | personal-use | 1 | (c) BORI; no licence; personal download intended | yes | yes | no | no |
| `gretil` | personal-use | 1 | CC BY-NC-SA 4.0 (TEI); legacy 'reference only' | yes | yes | conditions | no |
| `project-madurai` | personal-use | 1 | Free personal use; redistribution keeps header | yes | yes | conditions | unclear |
| `cologne-cdsl` | personal-use | 2 | CC BY-NC-SA 3.0 per dictionary (Apte 1957 excluded) | yes | yes | conditions | no |
| `vedaweb` | personal-use | 2 | CC BY-NC-SA 4.0 (text layers) / CC BY 4.0 (metadata) | yes | yes | conditions | no |
| `muktabodha` | personal-use | 3 | CC BY-NC 4.0 e-texts (AI NC); others ARR; no scraping | yes | yes | conditions | no |
| `sacred-texts` | personal-use | 3 | US PD texts; ISTA non-commercial terms | yes | yes | conditions | no |
| `titus` | personal-use | 3 | Free for scholarly, non-commercial use | yes | yes | unclear | no |
| `searchable-sanskrit-library` | personal-use | 5 | Upstream licences (NC) | yes | yes | conditions | no |
| `internet-archive` | restricted | 2 | Per item; user bears risk | unclear | unclear | conditions | unclear |
| `dcs-translations-folder` | restricted | 3 | None; mixes PD and (c) OUP | unclear | unclear | no | no |
| `gita-json-gita-gita` | restricted | 3 | Unlicense over third-party translations | unclear | unclear | no | no |
| `ia-digital-library-of-india` | restricted | 3 | None stated | unclear | unclear | unclear | unclear |
| `vachana-sanchaya` | restricted | 3 | None found; ai-train=no | yes | unclear | unclear | unclear |
| `vedic-heritage-portal` | restricted | 3 | No reproduction without IGNCA permission | yes | no | no | no |
| `ambuda` | restricted | 4 | Code MIT; data no licence | yes | unclear | unclear | unclear |
| `andhrabharati` | restricted | 4 | None found | yes | unclear | unclear | unclear |
| `bori` | restricted | 4 | All rights reserved | yes | no | no | no |
| `cltk-sanskrit-corpora` | restricted | 4 | PDM / ISTA / CC0 claims (overstated) | unclear | unclear | conditions | unclear |
| `ekatra-foundation` | restricted | 4 | All rights reserved | yes | unclear | no | no |
| `hathitrust` | restricted | 4 | PD volumes; bulk by request (NC research) | yes | unclear | conditions | unclear |
| `iitk-heritage-gita-supersite` | restricted | 4 | HCAL-1.2 tiers + ToU (no harvesting, no AI) | yes | no | no | no |
| `kathamrita-ramakrishnavivekananda-info` | restricted | 4 | None stated | yes | unclear | unclear | unclear |
| `kavita-kosh` | restricted | 4 | Poets' copyright; ai-train=no | yes | unclear | no | no |
| `sanskrit-raw-etexts` | restricted | 4 | None / per submodule | unclear | unclear | unclear | unclear |
| `tamil-virtual-academy` | restricted | 4 | All rights reserved (some CC0/BY-SA releases) | yes | unclear | unclear | unclear |
| `ttd-annamacharya-project` | restricted | 4 | All rights reserved | yes | no | no | no |
| `tukaram-com` | restricted | 4 | All rights reserved | yes | no | no | no |
| `indian-culture-portal` | restricted | 5 | Unclear (terms unreadable) | unclear | unclear | unclear | unclear |
| `nmm-namami-kriti-sampada` | restricted | 5 | Unclear (site unreachable) | unclear | unclear | unclear | unclear |
| `shaivam-org` | restricted | 5 | Unclear (bot wall) | unclear | unclear | unclear | unclear |
| `wisdomlib` | restricted | 5 | None stated; mixed PD/(c) | yes | unclear | unclear | unclear |
| `bbt-vedabase` | do-not-ingest | 5 | (c) BBT, all rights reserved | yes | no | no | no |
| `clay-sanskrit-library` | do-not-ingest | 5 | (c) Clay Sanskrit Library | yes | no | no | no |
| `dharmicdata` | do-not-ingest | 5 | ODbL over third-party (c) content | unclear | no | no | no |
| `dravidaveda` | do-not-ingest | 5 | All rights reserved; site compromised | yes | no | no | no |
| `epustakalay` | do-not-ingest | 5 | None; hosts in-copyright books | unclear | no | no | no |
| `gaudiya-grantha-mandira` | do-not-ingest | 5 | Unclear; old domain hijacked | unclear | unclear | unclear | unclear |
| `gita-press` | do-not-ingest | 5 | (c) Gita Press, all rights reserved | yes | no | no | no |
| `gujarati-lexicon` | do-not-ingest | 5 | All rights reserved | yes | no | no | no |
| `hf-gita-ramayana-misc` | do-not-ingest | 5 | Uploader tags without provenance | unclear | no | unclear | unclear |
| `hf-hinduism-scriptures-complete` | do-not-ingest | 5 | CC0 claim over scraped/LLM content | unclear | no | unclear | unclear |
| `hindisamay` | do-not-ingest | 5 | Authors' permission only | yes | no | no | no |
| `kamakoti-org` | do-not-ingest | 5 | Personal non-commercial; no copying w/o consent | yes | no | no | no |
| `ndli` | do-not-ingest | 5 | No data mining/harvesting | yes | no | no | no |
| `ramakrishna-advaita-ashrama` | do-not-ingest | 5 | No licence; ai-train=no | yes | no | no | no |
| `sanskrit-library` | do-not-ingest | 5 | No copying; no automated access | yes | no | no | no |
| `sanskritdocuments-org` | do-not-ingest | 5 | No scraping/bulk/AI ingestion w/o permission | yes | no | no | no |
| `stotranidhi` | do-not-ingest | 5 | Unclear (bot wall) | unclear | unclear | unclear | unclear |
| `valmikiramayan-net` | do-not-ingest | 5 | Modern (c) translation | yes | no | no | no |
| `vedicscriptures-gita-data` | do-not-ingest | 5 | GPL-3.0 over third-party (c) content | unclear | no | no | no |
| `vignanam` | do-not-ingest | 5 | Unclear; AI bots blocked | unclear | unclear | unclear | unclear |

## 3. Per-source findings

Quotes are verbatim, and every URL was fetched on 2026-12-04 unless it is marked "(snippet)" or "(blocked)".

### 3.1 Core Sanskrit corpora

**GRETIL** (`gretil`): personal-use, P1.
- Every TEI file says: *"Distributed under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License."* It adds: *"This e-text was provided to GRETIL in good faith that no copyright rights have been infringed. If anyone wishes to assert copyright over this file, please contact the GRETIL management… The file will be immediately removed pending resolution of the claim."*
  - Sources: https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_Rgveda-edAufrecht.xml and sa_bhagavadgItA-comm.xml.
- Legacy HTML/TXT files say: *"THIS GRETIL TEXT FILE IS FOR REFERENCE PURPOSES ONLY! COPYRIGHT AND TERMS OF USAGE AS FOR SOURCE FILE."* (…/1_sanskr/2_epic/mbh/ext/bhgce__u.htm). The info page says: *"the archived files are intended for reference purposes only"* (https://gretil.sub.uni-goettingen.de/gretinfobk.htm).
- Bulk download is sanctioned:
  - https://gretil.sub.uni-goettingen.de/gretil/1_sanskr.zip (295,862,698 bytes, Last-Modified 2020-09-15). There are also `3_nia.zip`, `4_drav.zip` and others.
  - The TEI collection is published in the TextGrid Repository (hdl:21.11113/48v3v.7, https://www.textgridrep.org/browse/48v3v.7).
- robots.txt: 404 (no rules).
- Caveats:
  - Some files came from sanskritdocuments.org or TITUS. Keep per-file provenance.
  - The 2020 zip predates the TEI licence headers. Prefer the TEI files.

**Digital Corpus of Sanskrit** (`dcs-hellwig`): redistributable (dcs/data only), P1.
- https://github.com/OliverHellwig/sanskrit/blob/master/dcs/data/readme.md: *"The data of the DCS and any data in child directories are licensed under the Creative Common BY 4.0 (CC BY 4.0) license."*
- The CoNLL-U layer has about 5.46 M words. It gives lemma, morphology and Vedic treebank data.
- **Conflict:** `corpus/GRETIL/readme` also claims CC BY 4.0 for reformatted GRETIL texts, which GRETIL distributes under CC BY-NC-SA. Treat that folder as personal-use.

**DCS `translations/` folder** (`dcs-translations-folder`): restricted.
- No licence is stated.
- It contains PD translations (Griffith, Oldenberg, Eggeling, Cowell) next to in-copyright ones: Olivelle (OUP), "RV-Jamison, Brereton.csv" (OUP 2014) and Gonda. Ingest only the PD files, or better, take them from PD primary sources.

**SARIT** (`sarit`): redistributable (share-alike), P1.
- There are about 90 TEI files at https://github.com/wujastyk/SARIT-corpus (active; sarit.indology.info now redirects to wujastyk.github.io/SARIT-corpus).
- Per-file `<availability>`: mostly CC BY-SA 4.0, some CC BY-SA 3.0, and one MIT (Dhaval Patel).
- The search UI also bundles GRETIL TEI (*"see each text's header for its licence"*). Those files keep NC-SA.

**Muktabodha Digital Library** (`muktabodha`): personal-use licence, but manual acquisition only, P3.
- https://muktabodha-digital-library.org/about:
  - *"Use of E-Text material is covered by Creative Commons license BY-NC 4.0"*
  - *"AI and machine-learning use: The non-commercial terms above also apply to training AI or machine-learning models on E-Text material."*
  - The IFP paper transcripts and Gokarna manuscripts are *"All Rights Reserved"*. Gokarna: *"may be viewed only online or downloaded for private study"*.
- Main-site terms (https://muktabodha.org/terms-and-conditions/): *"This website is intended solely for personal use"*. It prohibits *"use of any automated system or software to extract any information… (\"screen scraping\")"*.
- robots.txt on muktabodha.org and muktalib7.com: `Crawl-delay: 30`.
- The library entry is behind a Cloudflare Turnstile "Enter Library" check, which was not bypassed. The linked GitHub data repository (`muktabodha-v2/muktalib-v2-data`) is not public.
- **Action:** email info@muktabodha.org asking for the data export for personal, non-commercial indexing. Until then, download individual e-texts by hand.

**Heritage Scripture Server, IIT Kanpur** (`iitk-heritage-gita-supersite`): restricted. Use only for Tier A texts, and get even those elsewhere. P4.
- The Gita Supersite, Valmiki Ramayana and Ramcharitmanas sites now redirect to https://heritage.iitk.ac.in/.
- Heritage Content Access Licence HCAL-1.2 (issued 2026-11-13, https://heritage.iitk.ac.in/api/v1/license/) defines three tiers:
  - **Tier A** (moolam, mechanical transliterations, pre-modern Sanskrit commentaries): free.
  - **Tier B** (platform and community work): non-commercial with attribution. It may not be used as *"training, fine-tuning, evaluation or prompt data for a machine-learning model without a written agreement"*.
  - **Tier C** (others' translations and commentaries): the licence says *"gives no permission to use these works"*, and Tier C may not be obtained *"through the API, by scraping, or by any other automated means"*.
- Terms of Use (https://heritage.iitk.ac.in/terms, SPA) prohibit:
  - *"Use copyrighted or platform-made content to train AI or machine learning models without written permission"*
  - *"Reconstruct a competing database by systematically harvesting content via the API"*
- robots.txt disallows GPTBot, ClaudeBot, anthropic-ai, CCBot, Google-Extended and others.
- The API requires a key application, which was not made.

**gita/gita** (`gita-json-gita-gita`): restricted.
- The repository is under the Unlicense.
- `translation.json` (4,907 rows) and `commentary.json` (11,186 rows) bundle modern works by:
  - Swami Ramsukhdas (Gita Press)
  - Swami Chinmayananda and Swami Tejomayananda (Chinmaya Mission)
  - Swami Gambhirananda and Swami Adidevananda (Ramakrishna Order)
  - Swami Sivananda (Divine Life Society)
  - Purohit Swami (Faber 1935)
  - Dr S. Sankaranarayan
- The Unlicense cannot release these. Use only the verse text and the 13 pre-modern Sanskrit commentaries, cross-checked against GRETIL.

**vedicscriptures/bhagavad-gita-data** (`vedicscriptures-gita-data`): do-not-ingest. It is GPL-3.0 over the same third-party set, plus BBT (Prabhupada).

**Ambuda** (`ambuda`): restricted.
- The code is MIT. https://ambuda.org/about/terms says only *"You may read and share texts on Ambuda"* and *"Do not violate the law, including appropriate copyright laws"*.
- https://ambuda.org/about/code-and-data: *"Much of our text data comes from GRETIL"*. The Ramayana and Mahabharata come from John Smith's site, and the parse data from DCS. Text pages show *"No metadata available for this text"*.
- Ingest the upstreams instead. The `ambuda-project/gretil` snapshot says *"all documents are available under their original licenses"*.

**sanskritdocuments.org** (`sanskritdocuments-org`): **do-not-ingest.**
- The robots.txt and policy pages were readable today, although the proxy had returned 403 earlier.
- Homepage notice (https://sanskritdocuments.org/): files are *"meant to be used for personal study and research… Automated scraping, bulk downloading, database extraction, or ingestion of these formatted files for external websites, applications, or AI models is strictly prohibited without prior written permission."*
- robots.txt: `Content-signal: search=yes, ai-train=no, use=reference`, framed as an EU 2019/790 Art. 4 reservation. AI crawlers are disallowed.
- Request written permission if this material is wanted. Many GitHub and HF corpora silently contain sanskritdocuments files, so the blocklist should key on provenance strings ("sanskritdocuments", ".itx").

**github.com/sanskrit/raw_etexts and vishvAsa repos** (`sanskrit-raw-etexts`): restricted.
- There is no top-level licence. It has about 78 submodules with heterogeneous licences, and the vishvAsa/* repos have no LICENSE.
- Use it as a discovery map only.

**CLTK Sanskrit corpora** (`cltk-sanskrit-corpora`): restricted.
- `sanskrit_text_gitasupersite` claims the Public Domain Mark (*"These files are in the public domain and generously made publicly available by the Gita Supersite"*). That is valid only for moolam.
- `sanskrit_parallel_sacred_texts` uses the ISTA licence. `sanskrit_text_wikisource` claims CC0, which overstates Wikisource's CC BY-SA.

**The Sanskrit Library** (`sanskrit-library`): do-not-ingest for automation.
- https://sanskritlibrary.org/agreement.html (terms as of 23 Dec 2003): users may not *"Copy, reproduce, republish… in any way material"* beyond a personal Limited License. They also may not *"Use devices… designed to provide repeated automated access"*.
- Its dictionary digitisations reach us legitimately through Cologne.

**TITUS** (`titus`): personal-use, P3.
- https://titus.uni-frankfurt.de/texte/texte2.htm: *"Those texts that can be downloaded via http can be used freely for scholarly purposes, provided that they are quoted as sources and the name(s) of the editor(s) and the date of last changes are indicated in publications. The texts must not be used for any kind of commercial usage."*
- robots.txt disallows `/restricted/`, `/private/` and `/search/`.
- Use it for verification. DCS and GRETIL cover most of the same Vedic material in better formats.

**Cologne Digital Sanskrit Dictionaries** (`cologne-cdsl`): personal-use, P2.
- Downloads: https://www.sanskrit-lexicon.uni-koeln.de/ (per-dictionary zips) and https://github.com/sanskrit-lexicon/csl-orig.
- **Conflict:** the repo LICENSE is CC BY-SA 4.0, but each dictionary header says, e.g. in `mwheader.xml`: *"Copyright © 2014 The Sanskrit Library and Thomas Malten"* / *"All rights reserved other than those granted under the Creative Commons Attribution Non-Commercial Share Alike license"* (by-nc-sa/3.0). It adds: *"Permission is granted to build upon this work non-commercially, as long as credit is explicitly acknowledged exactly as described herein"*. The header governs.
- **Exclude `ap` (Apte 1957–59):** *"Copyright © 1957-1959 Prasad Prakashan… No part of this publication may be stored… without the permission of Prasad Prakashan."*
- A few dictionaries are GPL-3 or CC BY 4.0.
- robots.txt disallows `getword.php`, `servepdf.php` and `/cgi-bin/`. Use the zips.

**VedaWeb** (`vedaweb`): personal-use, P2.
- The web platform returns HTTP 418 *"Bot Detection"* (not bypassed). The data is on GitHub (`cceh/c-salt_vedaweb_tei`, now `VedaWebProject/vedaweb-data`).
- Per-layer headers: text and translation layers are *"Distributed under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License"*. Metadata layers are CC BY 4.0.

**Mahabharata e-text by John Smith** (`bombay-indology-mahabharata`): personal-use, P1.
- https://indology.info/bombay/mahabharata/text/UR/MBh00.txt: *"The electronic text of the Mahabharata is Copyright (C) The Bhandarkar Oriental Research Institute (BORI), Pune. This authorised and regularly updated text is available only via the web page https://indology.info/bombay/mahabharata/statement.html."*
- Downloading for study is the intended use. There is no right to re-host. GRETIL's Mahabharata files derive from this text, so BORI's claim governs them too.

**BORI** (`bori`): restricted. Its site says *"All Rights Reserved"*. There is no public bulk route, and permissions go via BORI.

**Searchable Aggregate Library of Sanskrit Etexts** (`searchable-sanskrit-library`): personal-use, P5.
- INDOLOGY announcement, 2026-02-15 (https://list.indology.info/pipermail/indology/2026-February/061679.html): 1,501 e-texts copied from GRETIL, SARIT, U. Texas, DCS and Muktabodha, from collections *"whose licensing permits their copying for non-commercial use"*.
- Use the upstream sources.

### 3.2 General public-domain libraries

**Wikisource** (`wikisource`): redistributable, P1, **via dumps only**.
- https://dumps.wikimedia.org/legal.html: text is under GFDL and CC BY-SA 4.0. The Terms of Use say: *"Any reuse must comply with the underlying license(s)."*
- en.wikisource copyright policy: *"The copyright laws applicable to Wikisource are primarily those of the United States"*.
- Dump sizes (pages-articles, early Dec 2026):

  | Language | Size |
  |---|---|
  | sa | 235 MB |
  | hi | 124 MB |
  | gu | 33 MB |
  | mr | 68 MB |
  | ta | 329 MB |
  | bn | 357 MB |
  | te | 157 MB |
  | kn | 81 MB |
  | ml | 59 MB |
  | or | 8 MB |
  | pa | 35 MB |
  | en | 3.45 GB |

- **API etiquette** (https://www.mediawiki.org/wiki/API:Etiquette): *"Set an informative User-Agent string with contact information"*. The 2026 limits (https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits) are:
  - unidentified clients: 10 req/min
  - clients with a compliant User-Agent: 200 req/min
  - at most 3 concurrent requests, and honour Retry-After
- Our generic, contact-less UA got HTTP 429 almost immediately. That also conflicts with the WMF User-Agent policy (contact info required, or the client *"may be blocked"*).
- **Decision:** use the monthly dumps.
- Notable holdings:
  - mr: ज्ञानेश्वरी with chapter pages.
  - kn: the Karnataka government's CC-released Vachana and Dasa volumes.
  - en: Griffith, SBE, Ganguli and Vivekananda.

**Karnataka CC Kannada classics** (`karnataka-cc-kannada-classics`): redistributable, P2.
- Bangalore Mirror via CIS-India (2014): 105 books, including 15 volumes of the Samagra Vachana Samputa and 35 volumes of the Samagra Dasa Sahitya, released under a Creative Commons licence that lets anyone *"use the work in a commercial product or otherwise, and to modify it"*. *"Contents will now be available in Wikisource."*
- The exact CC variant was not verified. Check each index page.

**Internet Sacred Text Archive** (`sacred-texts`): personal-use, P3.
- robots.txt allows `/`, but every content page returned a Cloudflare *"Just a moment…"* challenge (blocked).
- From snippets of its ToS/FAQ: ISTA texts *"are believed to be in the public domain"* and *"may be copied electronically for any non-commercial purpose, provided the notice of attribution is left intact"*.
- The ISTA licence text (via `cltk/sanskrit_parallel_sacred_texts/LICENSE`) covers *"material in the public domain or… copyrighted material which is redistributed non-commercially under the condition that it remain intact"*.
- The underlying translations are US-PD. Get the same works from PG, Wikisource or IA to keep them in the redistributable bucket.

**Project Gutenberg** (`project-gutenberg`): redistributable, P1.
- www.gutenberg.org returned 503 *"Temporarily Down for Maintenance"*.
- Sanctioned mirrors that work: https://gutenberg.pglaf.org/ (PGLAF's own; README, GUTINDEX.ALL and metadata.json dated Nov 2026), https://mirrors.xmission.com/gutenberg/, https://mirror.csclub.uwaterloo.ca/gutenberg/ and https://mirrors.ocf.berkeley.edu/gutenberg/.
- eBook licence (e.g. https://gutenberg.pglaf.org/2/3/8/2388/2388.txt): *"This eBook is for the use of anyone anywhere at no cost and with almost no restrictions whatsoever."* The licence adds: *"If you do not charge anything for copies of this eBook, complying with the rules is very easy."*. Section 1.C: *"If an individual work is in the public domain in the United States and you are located in the United States, we do not claim a right to prevent you from copying, distributing…"* Strip "Project Gutenberg" references to redistribute freely.
- Relevant ebooks:

  | Ebook | Work |
  |---|---|
  | #2388 | Arnold, Song Celestial |
  | #15474–15477 | Ganguli, Mahabharata |
  | #24869 | Griffith, Ramayan |
  | #16295 | Thibaut, Vedanta-Sutras |
  | #46531, #71063–71326 | Mitra, Yoga-Vasishtha |
  | #66208 | M. N. Dutt, Vishnupuranam |
  | #55674 | SBE vol. 6 |

**Internet Archive** (`internet-archive`, `ia-digital-library-of-india`): restricted, item by item.
- https://help.archive.org/help/rights/: *"Our Terms of Use require that users make use of the Internet Archive's Collections at their own risk and ensure that such use is non-infringing."*
- robots.txt disallows only `/control/` and `/report/`.
- The DLI collection has 578,534 items (about 54k Sanskrit). The sample metadata carries **no rights field**, and DLI scanned many in-copyright books.
- Accept only items whose title-page date and author death date pass §6.

**HathiTrust** (`hathitrust`): restricted.
- The site is behind a Cloudflare challenge (blocked).
- Search snippets of the official datasets page (not verified verbatim): PD full-text datasets are provided on request for non-commercial research, and Google-digitised volumes need an institutional agreement.
- Use it for verification and citations.

### 3.3 Tamil and other regional corpora

**Project Madurai** (`project-madurai`): personal-use, P1. There are about 1,090 Tamil e-texts.
- https://www.projectmadurai.org/: *"anyone located anywhere may download a copy for personal use or read what we publish on the internet, free of charge"*.
- *"Distribution of the etext collections of Project Madurai by third parties is permitted, provided the header page containing the Project Logo and credit acknowledgements are kept intact. Please contact the Project Coordinators before online distribution."*
- robots.txt allows everything.

**Tamil Virtual Academy** (`tamil-virtual-academy`): restricted.
- tamildigitallibrary.in: *"Copyright © 2026, All rights reserved by Tamil Virtual Academy"*. tamilvu.org returned 403.
- Commons and a CC-wiki page record CC0 and CC BY-SA releases. Take those via ta.wikisource.

**shaivam.org**: restricted, because the terms are behind a bot wall.

**dravidaveda.org**: do-not-ingest. It says *"All rights reserved"*, and the homepage carried injected gambling spam, so the site looks compromised.

**Vachana Sanchaya** (`vachana-sanchaya`): restricted. robots.txt has `Content-Signal: search=yes,ai-train=no,use=reference`. Use the kn.wikisource CC volumes instead.

**AndhraBharati** (`andhrabharati`): restricted. robots.txt has `Crawl-delay: 1`, and no terms were found.

**TTD Annamacharya Project** (`ttd-annamacharya-project`): restricted. It says *"Copyright © 2015-2026 Tirumala Tirupati Devasthanams(TTD), All Rights Reserved"*. The lyrics are PD, but take them from te.wikisource or PD prints.

**tukaram.com**: restricted. It says *"© 2025 tukaram.com All rights reserved"* and has `Crawl-delay: 10`. For the Marathi text, use mr.wikisource, GRETIL's Marathi files and PD prints. For English, use Fraser & Marathe (1909–15).

**Kathamrita (Bengali)** (`kathamrita-ramakrishnavivekananda-info`): restricted. No licence is stated. The text by M. (d. 1932) is PD in India. Check bn.wikisource first.

### 3.4 Government of India portals

**Vedic Heritage Portal** (`vedic-heritage-portal`): restricted.
- https://vedicheritage.gov.in/copyright-policy/: *"The contents of this website can not be reproduced partially or fully, without written permission from Indira Gandhi National Center for the Arts or the contributor"*.
- The recitation audio is unique. Ask IGNCA for permission.

**NDLI** (`ndli`): do-not-ingest. https://ndl.iitkgp.ac.in/terms bars *"any data mining, data harvesting, data extraction"* and limits use to *"personal and/or institutional learning"*.

**NMM/Namami** and **Indian Culture portal**: unclear. Namami was unreachable, and the Indian Culture terms page is a JS shell.

### 3.5 Hugging Face and GitHub datasets

**Itihasa** (`hf-itihasa`): redistributable, P2.
- https://huggingface.co/datasets/rahular/itihasa is tagged `apache-2.0`. It holds 93,033 Sanskrit–English pairs from M. N. Dutt's translations (Dutt d. 1912, so PD).

**DharmicData** (`dharmicdata`): do-not-ingest.
- It uses the ODbL. Its README cites IITK Gita/RCM (with Swami Ramsukhdas' commentary), the Vedic Heritage Portal and sacred-texts. ODbL covers the database, not the copyrighted contents.

**Other HF datasets** (`hf-gita-ramayana-misc`, `hf-hinduism-scriptures-complete`): do-not-ingest.
- `yashnbx/gita_supersite_dump` is an IITK scrape.
- `Tanuj32/hinduism-scriptures-complete` claims CC0 over *"170,000+ TXT files"* from third-party sites plus LLM outputs and 151 PDFs. That is licence laundering.

### 3.6 Publishers and devotional portals (modern copyrighted work)

| source_id | Key evidence |
|---|---|
| `gita-press` | *"© 2026 Gita Press, Gorakhpur … All rights reserved"*. robots.txt disallows `/api/` and `/cms/`. |
| `bbt-vedabase` | *"Content used with permission of © The Bhaktivedanta Book Trust International, Inc. All rights reserved."* `Crawl-delay: 10`. |
| `ramakrishna-advaita-ashrama` | advaitaashrama.org blocked our client (*"Sorry, you have been blocked"*). robots.txt has `Content-Signal: … ai-train=no`. |
| `kamakoti-org` | *"intended for personal non-commercial use… you agree and undertake not to download, use, copy, reproduce… without the prior written consent of the respective rightful owners."* (https://www.kamakoti.org/main/terms_of_service.html) |
| `vignanam` | robots.txt blocks AI crawlers. The terms page returned *AccessDenied*. |
| `stotranidhi` | Cloudflare challenge. The terms could not be read. |
| `wisdomlib` | No terms page (404). It mixes PD and ISBN-sold modern translations. |
| `valmikiramayan-net` | Modern translation (completed 2006). |
| `clay-sanskrit-library` | *"Copyright 2026 © Clay Sanskrit Library"*. `Crawl-delay: 10`. |
| `gaudiya-grantha-mandira` | granthamandira.org now serves gambling spam. Block it. |
| `kavita-kosh` | *"Poems collected in Kavita Kosh are copyrighted by the respective poets and are, therefore, not available under any public license"*. robots.txt has `ai-train=no`. |
| `gujarati-lexicon` | *"Copyright @2020 www.gujaratilexicon.com. All Rights Reserved"*. |
| `ekatra-foundation` | *"© 2026 Ekatra Foundation. All rights reserved."* |
| `epustakalay` | Hosts in-copyright modern books with no licence. |
| `hindisamay` | Works posted with authors' permission. |

## 4. Recommended ingestion order (personal use)

**Phase 0, guardrails (before any download).**
- Every chunk carries `source_id`, `rights_class`, `license`, `attribution`, `upstream_url`, `retrieved_on` and a `sha256`.
- Load the do-not-ingest list into the importer as a hard blocklist. Match on source_id, domain and provenance strings, e.g. "sanskritdocuments", "gitasupersite", "vedabase", "Ramsukhdas", "Gambhirananda", "Prabhupada", "Chinmayananda".

**Phase 1, open and high-value backbone.**
1. **GRETIL TEI**, about 798 Sanskrit files, plus the Dravidian and NIA zips.
2. **SARIT** (git).
3. **DCS** `dcs/data` CoNLL-U (git), for lemma and morphology search.
4. **Wikisource dumps**: sa, hi, mr, ta, bn, gu, kn, te, en, plus ml, or and pa.
5. **Project Gutenberg** via gutenberg.pglaf.org: the PD English translations listed in §6.
6. **Itihasa**: M. N. Dutt's English aligned to Ramayana and Mahabharata ślokas.

**Phase 2, personal-use reference layers.**

7. **Cologne CDSL** dictionaries: MW, PWG, Apte 1890 and others, excluding `ap`.
8. **BORI Mahabharata e-text** from John Smith (critical edition).
9. **Project Madurai**: Tamil Thirumurai, Prabandham, Kamba Ramayanam and others.
10. **VedaWeb** Rigveda data (git), plus **Muktabodha** CC BY-NC e-texts acquired manually, or after Muktabodha grants a data export.

**Phase 3, item by item.**
- Internet Archive and DLI scans of PD editions, using the §6 rules.
- PD files from the DCS translations folder.
- PD subsets of gita/gita (verses and pre-modern commentaries only).
- TITUS, for verification.
- Kannada CC volumes, after a licence check.

**Phase 4, only after written permission.** Muktabodha bulk data, sanskritdocuments.org, the Vedic Heritage Portal (audio), BORI apparatus, Ekatra and AndhraBharati.

## 5. Separation policy

| Bucket | Content | Allowed | Never |
|---|---|---|---|
| `library/redistributable/` | PD and open licences (CC BY, CC BY-SA, Apache, PDM-verified) | Local index; may be exported or shared with attribution and SA terms | Mixing with NC text in one exported file |
| `library/personal/` | NC and personal-use grants (GRETIL, Cologne, VedaWeb, Muktabodha, BORI/John Smith, Project Madurai, TITUS, sacred-texts) | Local index; private RAG answers with attribution | Exporting, publishing, syncing to shared or cloud storage, inclusion in any distributed build, commercial use, model training |
| `library/restricted/` (quarantine) | Mixed or unclear items awaiting review | Kept as metadata or link only, not indexed, until cleared item by item | Bulk indexing |
| `blocklist` | do-not-ingest sources | Recorded for provenance checks only | Download or indexing |

Rules:
1. **Most restrictive wins.** An index, embedding store, summary or translation built from more than one bucket takes the most restrictive class of its inputs. Keep separate vector indexes or partitions per bucket, so that the redistributable index can be exported cleanly later.
2. **Attribution travels with the chunk.** RAG answers cite source_id, edition and licence, using the attribution strings in `sources.json`.
3. **Share-alike tracking.** Derived text made from CC BY-SA or CC BY-NC-SA material inherits that licence. Note this before exporting anything.
4. **AI usage.**
   - Personal-use and NC material should go only to a local model, or to a hosted LLM used purely for personal, non-commercial queries. Muktabodha explicitly extends its NC term to AI/ML use.
   - Never fine-tune on, or send to a model, anything from sources with AI prohibitions: IITK Tier B/C, sanskritdocuments, Kavita Kosh, Vachana Sanchaya and Advaita Ashrama (`ai-train=no`).
5. **Re-verification.** Each source has `verified_on`. Re-check terms before any change of scope, and at least yearly. IITK's licence changed in Nov 2026, Muktabodha's site was rebuilt in 2026, and the Wikimedia limits are new in 2026.
6. **Takedown.** Honour GRETIL-style takedown notices by removing an item from all buckets and indexes.

## 6. Copyright status of common public-domain English translations

How the status is worked out (as of 2026-12-04):
- **United States:**
  - Works *published* in 1930 or earlier are PD. 1931 publications enter PD on 1 Jan 2027.
  - Foreign works from 1931 onward may have had their copyright *restored* by the URAA (1996) if they were still protected at home on 1 Jan 1996. They then run 95 years from publication.
- **India:** the author's life plus 60 years, counted from 1 January after death. Authors who died in 1965 or earlier are PD.
- **UK/EU:** life plus 70 years. Authors who died in 1955 or earlier are PD.
- **US PD is not worldwide PD.** Wikisource and Project Gutenberg certify only US status.
- A modern reprint's new introduction, notes or revisions carry their own copyright. Use the original edition's text.
- Death dates below are standard bibliographic data. Those marked † were **not verified** in this research. Check them against the scan's title page before relying on them outside the US.

| Work (translator) | First published | Translator died | US | India (life+60) | UK/EU (life+70) |
|---|---|---|---|---|---|
| Rigveda, Samaveda, White Yajurveda, Atharvaveda (R. T. H. Griffith) | 1889–1899 | 1906 | PD | PD | PD |
| Ramayan of Valmiki, verse (Griffith) | 1870–74 | 1906 | PD | PD | PD |
| Mahabharata (K. M. Ganguli; pub. P. C. Roy) | 1883–96 | 1908 | PD | PD | PD |
| Ramayana, Mahabharata, Puranas, prose (M. N. Dutt) | 1891–1905 | 1912 | PD | PD | PD |
| Vishnu Purana (H. H. Wilson) | 1840 | 1860 | PD | PD | PD |
| Upanishads, SBE 1 and 15 (F. Max Müller) | 1879, 1884 | 1900 | PD | PD | PD |
| Bhagavadgita, SBE 8 (K. T. Telang) | 1882 | 1893 | PD | PD | PD |
| Laws of Manu, SBE 25 (G. Bühler) | 1886 | 1898 | PD | PD | PD |
| Vedanta-Sutras with Śaṅkara, SBE 34 and 38; with Rāmānuja, SBE 48 (G. Thibaut) | 1890, 1896, 1904 | 1914 | PD | PD | PD |
| Śatapatha Brāhmaṇa, SBE 12–44 (J. Eggeling) | 1882–1900 | 1918 | PD | PD | PD |
| Gṛhya-sūtras, SBE 29–30; Vedic Hymns, SBE 46 (H. Oldenberg) | 1886–1897 | 1920 | PD | PD | PD |
| Song Celestial (Edwin Arnold) | 1885 | 1904 | PD | PD | PD |
| Ramayana of Tulsi Das (F. S. Growse) | 1876–83 | 1893 | PD | PD | PD |
| Tiruvacagam (G. U. Pope) | 1900 | 1908 | PD | PD | PD |
| Yoga-System of Patañjali, HOS 17 (J. H. Woods) | 1914 | 1935 | PD | PD | PD |
| Srimad Devi Bhagavatam, SBH 26 (Swami Vijnanananda) | 1921–22 | 1938 | PD | PD | PD |
| Yoga-Vasishtha (Vihari-Lala Mitra) | 1891–99 | † | PD | likely PD † | likely PD † |
| Poems of Tukarama (J. N. Fraser and K. B. Marathe) | 1909–15 | † | PD | likely PD † | check † |
| Thirteen Principal Upanishads, **1st ed.** (R. E. Hume) | 1921 | 1948 | PD | PD | PD |
| Thirteen Principal Upanishads, **2nd rev. ed.** | **1931** | 1948 | **not PD until 2027-01-01** | PD | PD |
| The Geeta (Shri Purohit Swami; Faber) | 1935 | 1941 | **unclear; likely protected until 2031 (URAA)** | PD | PD |
| Bhagavad Gita (Swami Sivananda) | 1940s | 1963 | **unclear; likely protected (URAA)** | PD since 2024 | protected until 2034 |
| The Gospel of Sri Ramakrishna (Swami Nikhilananda) | 1942 | 1973 | protected | protected | protected |
| Gita, Upanishad and Brahmasutra translations (Swami Gambhirananda) | 1950s–80s | 1988 | protected | protected | protected |
| Bhagavad-gita As It Is, etc. (A. C. Bhaktivedanta Swami) | 1968–77 | 1977 | protected | protected | protected |

Practical rules:
- **Default to translations published in 1930 or earlier.** Hume, Purohit and Sivananda illustrate the traps. The 1921 Hume edition is PD in the US. The 1931 revision is not, until 2027.
- Swami Vivekananda (d. 1902) is PD for the lectures and writings themselves. Later editorial notes in Advaita Ashrama editions may not be.
- Works the user reads under Indian law (life+60) may be PD in India but not in the US, e.g. Sivananda. Since Ananta is personal and local, the user's own country governs. Record both statuses per work.

## 7. Unresolved questions

1. **Muktabodha:** will it grant read access to `muktabodha-v2/muktalib-v2-data` for personal, non-commercial indexing? Ask info@muktabodha.org. Until then, acquire files manually.
2. **sanskritdocuments.org:** would it give written permission for a private, local, non-AI-training index? Ask via the site contact.
3. **GRETIL:** does the CC BY-NC-SA statement cover the 2020 `1_sanskr.zip` legacy files, which say "reference purposes only"? Is the BORI copyright on GRETIL's Mahabharata files compatible with NC-SA? Ask GRETIL (SUB Göttingen).
4. **Conflicting licences:**
   - DCS `corpus/GRETIL` CC BY vs. GRETIL's NC-SA.
   - Cologne repo CC BY-SA 4.0 vs. per-dictionary CC BY-NC-SA 3.0.
   - gita/gita Unlicense, DharmicData ODbL and CLTK PDM vs. third-party copyright.
   - In every case the registry applies the more restrictive terms.
5. **BORI / John Smith:** are derivatives allowed, e.g. word-split or annotated versions? Is offline mirroring permitted?
6. **Pages not readable (bot walls):**
   - sacred-texts ToS, HathiTrust AUP, Advaita Ashrama, shaivam.org, stotranidhi, VedaWeb site.
   - vignanam terms (AccessDenied), Indian Culture terms (JS), namami.gov.in (unreachable), tamilvu.org (403).
   - gutenberg.org was in maintenance (503) and should be re-checked.
7. **Wikimedia API identity:** the policy requires contact info in the UA, which conflicts with the generic-identity rule. Either use dumps only (recommended) or create a non-personal project contact, such as a project URL or role mailbox.
8. **Kannada CC release:** which exact CC licence, and which titles? **Tamil Virtual Academy:** what is the list of CC0 and CC BY-SA titles?
9. **TITUS:** does "scholarly purposes" cover private study indexing? It is treated as yes in the registry. Confirm with TITUS if relied on heavily.
10. **Hosted LLMs:** is sending personal-use NC chunks to a hosted LLM for private Q&A within each licence? It is probably fine for CC NC licences, since the use is non-commercial and nothing is redistributed. Ananta should prefer local inference for the personal bucket in any case.
11. **Unverified death dates:** V. L. Mitra, J. N. Fraser and K. B. Marathe. **Unverified licence:** the University of Texas Dharma/Upanishad e-texts named in the Spier aggregate.
12. **Governing law:** the user's country of residence is not known to this research, and it decides the non-US PD columns.

## 8. What any future commercial use would require

1. **Drop or license all NC and personal-use sources.**
   - This means GRETIL, Cologne CDSL, VedaWeb text layers, Muktabodha (AI use included), TITUS, the sacred-texts ISTA markup and the BORI/John Smith Mahabharata.
   - Project Madurai's commercial position is unclear.
   - Each needs either a written commercial licence or replacement by an independent digitisation of PD printed editions (OCR and proofreading, with our own provenance).
2. **Honour share-alike.** Text derived from SARIT, Wikisource or CC BY-SA dictionaries must be released under CC BY-SA, with attribution. Decide early whether model outputs or embeddings are adaptations.
3. **Strip Project Gutenberg trademarks** or follow the PG licence, which requires a 20% royalty for commercial use under the PG name.
4. **Check PD status per market.** US, India and EU rules differ, and URAA-restored works (e.g. Purohit, Sivananda) are traps.
5. **EU database rights and text-and-data-mining (TDM) opt-outs.**
   - GRETIL, Cologne, TITUS and VedaWeb are German-made databases. Substantial extraction can be covered by the EU sui generis database right even where the texts are PD.
   - Commercial TDM in the EU must respect machine-readable reservations under DSM Art. 4, such as the `ai-train=no` signals of sanskritdocuments, Kavita Kosh, Vachana Sanchaya and Advaita Ashrama.
6. **Written agreements for specific holdings:** IITK (HCAL Tier B), IGNCA (Vedic Heritage Portal, including performer rights in the recitation audio), BORI, sanskritdocuments, Kamakoti, and publishers (Gita Press, BBT, Ramakrishna Math/Advaita Ashrama, Chinmaya Mission, Divine Life Society) for any modern translation or commentary.
7. **Operational compliance:** a provenance audit trail per chunk, a takedown process, attribution display in the UI, and no use of third-party trade names, e.g. "Gita Supersite" or "Vedabase", as product branding.
8. **Model training:** none of the personal-use sources may be used to train or fine-tune a commercial model. Muktabodha says so explicitly, and IITK, Kavita Kosh and sanskritdocuments prohibit it outright.
