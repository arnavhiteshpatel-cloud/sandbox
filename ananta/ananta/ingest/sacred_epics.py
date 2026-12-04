"""Epics and Purāṇas in public-domain English translations, planned source: sacred-texts.com.

STATUS: DISABLED. Nothing is downloaded from sacred-texts.com, by design. See docs/ingest/SACRED_EPICS.md.

Checked 2026-12-04:
  * robots.txt allows `*` everywhere except /signup and /login, BUT
  * every content page (/hin/maha/index.htm, /hin/m05/m05033.htm, /sitemap.xml, /downloads, ...) returns
    HTTP 403 with `cf-mitigated: challenge`, a Cloudflare bot challenge. Only the CDN-cached home page and
    /terms answer 200. The site is now a SvelteKit app, not the classic static HTML layout; AND
  * the current Terms of Service (https://sacred-texts.com/terms, section 4 "Acceptable Use") say:
    "You agree not to ... interfere with, overload, scrape, or attempt to gain unauthorised access to the
    service outside its documented interfaces." No documented interface for bulk text exists. The operator
    sells an offline USB copy of the archive instead.

Getting past the challenge (browser-spoofing user agent, headless browser, solving the JS challenge)
would get around the operator's access control and break its terms, so this ingester does not do that.
The translations are public domain and can come from other sources. TARGETS records the planned
editions so an ingester for an approved source can reuse the ids and ref systems.
"""
from __future__ import annotations

import sys

SOURCE_ID = "sacred-texts"
BLOCKED_REASON = (
    "sacred-texts.com is not ingested: content pages answer with a Cloudflare bot challenge (HTTP 403, "
    "cf-mitigated: challenge) and the site's Terms of Service (section 4) prohibit scraping outside "
    "documented interfaces. See docs/ingest/SACRED_EPICS.md for alternative public-domain sources."
)

# edition_id -> planned metadata. Translator and year are bibliographic facts about the printed books.
# These sacred-texts URLs come from the brief and could NOT be opened to check them (see above).
TARGETS = {
    "mahabharata.en.ganguli": dict(
        work_id="mahabharata", author="Kisari Mohan Ganguli", year="1883–1896",
        planned_url="https://sacred-texts.com/hin/maha/index.htm",
        ref_system="ganguli book.section.paragraph (Calcutta/vulgate sectioning; NOT critical-edition numbering)"),
    "ramayana-valmiki.en.griffith": dict(
        work_id="ramayana-valmiki", author="Ralph T. H. Griffith", year="1870–1874",
        planned_url="https://sacred-texts.com/hin/rama/index.htm",
        ref_system="griffith book.canto (Griffith's own canto numbering; not critical edition)"),
    "vishnu-purana.en.wilson": dict(
        work_id="vishnu-purana", author="Horace Hayman Wilson", year="1840",
        planned_url="https://sacred-texts.com/hin/vp/index.htm",
        ref_system="wilson book.chapter.paragraph"),
    "garuda-purana.en.wood-subrahmanyam": dict(
        work_id="garuda-purana", author="Ernest Wood and S. V. Subrahmanyam", year="1911",
        planned_url="https://sacred-texts.com/hin/gpu/index.htm",
        ref_system="wood-subrahmanyam chapter.paragraph (Pretakhaṇḍa portion; SBH vol. 9)"),
    "devi-bhagavata-purana.en.vijnanananda": dict(
        work_id="devi-bhagavata-purana", author="Swami Vijñānānanda (Hari Prasanna Chatterji)", year="1921–1922",
        planned_url="https://sacred-texts.com/hin/db/index.htm",
        ref_system="vijnanananda book.chapter.paragraph"),
}


def run() -> list[str]:
    """Writes no editions. Explains why on stderr and returns []."""
    print(BLOCKED_REASON, file=sys.stderr)
    return []


if __name__ == "__main__":
    made = run()
    for x in made:
        print(x)
    sys.exit(0 if made else 2)
