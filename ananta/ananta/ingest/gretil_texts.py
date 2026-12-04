"""Per-text configuration for the GRETIL ingest (see ananta.ingest.gretil).

Every entry names the GRETIL TEI file, the Ananta work id (DCS ids are reused where the work
exists in DCS), the segmentation mode, the reference prefixes found in the file and how they map
to the work's standard citation.  `expect` is the verse/sūtra count we expect from the printed
edition or from GRETIL's own numbering; validation compares against it.
"""
from __future__ import annotations

import re

from .gretil import Stream, Text, dotted, katha_alt, ref_before_slash


def canon(num: str) -> str:
    """'01.01.001' -> '1.1.1', '1,2.3' -> '1.2.3'; non-numeric components are kept."""
    parts = [p for p in re.split(r"[.,:]", num) if p != ""]
    return ".".join(str(int(p)) if p.isdigit() else p for p in parts)


def canon_slash(num: str) -> str:
    return canon(num.split("/")[0])


def strip_star(num: str) -> str:
    return canon(num.rstrip("*"))


def brahmapurana(num: str) -> str:
    return canon(num.split("/")[0])


def upadesha(num: str) -> str:
    # 'I,1.1' -> 'I.1.1' (GRETIL: I = metrical part, 19 prakaraṇas; II = prose part, 3 prakaraṇas)
    return canon(num)


DCS_SAME = "Not in DCS"

TEXTS: list[Text] = [
    # ------------------------------------------------------------------ Upaniṣads (+ Śaṅkara)
    Text(key="sa_IzopaniSad-or-IzAvAsyopaniSadkANva-recension-comm", work="isha-upanishad",
         title="Īśā Upaniṣad (Kāṇva)", mode="commented", prefixes=["IsUp"], comm_prefixes=["IsUpBh"],
         comm_title="Īśopaniṣadbhāṣya ascribed to Śaṅkara", comm_author="Śaṅkara (attributed)",
         comm_edition_id="isha-upanishad.cm.sa.shankara.gretil", mula_bold=True, expect=18,
         expect_note="18 mantras of the Kāṇva recension", ref_system="mantra (Kāṇva recension, 1–18)",
         category="upanishad", tradition="vedic",
         notes="Īśā Upaniṣad is not in DCS. Mūla checked by the contributors against Limaye & Vadekar, "
               "Eighteen Principal Upaniṣads (Poona 1958); the commentary is not proof-read (legacy header)."),
    Text(key="sa_praznopaniSad-comm", work="prashna-upanishad", title="Praśna Upaniṣad",
         mode="commented", prefixes=["PrUp"], comm_prefixes=["PrUpBh"], mula_bold=True,
         comm_title="Praśnopaniṣadbhāṣya ascribed to Śaṅkara", comm_author="Śaṅkara (attributed)",
         comm_edition_id="prashna-upanishad.cm.sa.shankara.gretil", expect=67,
         expect_note="67 mantras in 6 praśnas (16+13+12+11+7+8)", ref_system="praśna.mantra",
         category="upanishad", tradition="vedic", notes="Praśna Upaniṣad is not in DCS."),
    Text(key="sa_mANDUkyopaniSad-comm", work="mandukya-upanishad", title="Māṇḍūkya Upaniṣad",
         mode="commented", prefixes=["MandUp"], comm_prefixes=["MandUpC"], mula_bold=False,
         extra_streams=[Stream(prefixes=["MandUpK"], comm_prefixes=["MandUpKC"], work="mandukya-karika",
                               title="Āgamaśāstra (Māṇḍūkya-kārikā) of Gauḍapāda", emit_mula=False,
                               comm_title="Āgamaśāstravivaraṇa (bhāṣya on Gauḍapāda's kārikās) ascribed to Śaṅkara",
                               comm_author="Śaṅkara (attributed)",
                               comm_edition_id="mandukya-karika.cm.sa.shankara.gretil", ref=lambda n: canon(n),
                               ref_system="prakaraṇa.kārikā (as mandukya-karika.sa.gretil)")],
         comm_title="Māṇḍūkyopaniṣadbhāṣya ascribed to Śaṅkara (on the 12 mantras)", comm_author="Śaṅkara (attributed)",
         comm_edition_id="mandukya-upanishad.cm.sa.shankara.gretil", expect=12,
         expect_note="12 mantras", ref_system="mantra (1–12)", category="upanishad", tradition="vedic",
         notes="Māṇḍūkya Upaniṣad is not in DCS. This file (Sansknet, 'Āgamaśāstra' with Śaṅkara's comm.) "
               "interleaves the 12 mantras with Gauḍapāda's kārikās; the mantras (MandUp_) + Śaṅkara's commentary "
               "on them, and Śaṅkara's commentary on the kārikās (MandUpKC_, aligned to the kārikā refs) are "
               "taken from it; the kārikā mūla itself comes from Schreiner's Āgamaśāstra file."),
    Text(key="sa_gauDapAda-AgamazAstra", work="mandukya-karika", title="Āgamaśāstra (Māṇḍūkya-kārikā) of Gauḍapāda",
         prefixes=["GpK"], ref=canon, expect=215, expect_note="215 kārikās in 4 prakaraṇas (29+38+48+100)",
         ref_system="prakaraṇa.kārikā (1: Āgama, 2: Vaitathya, 3: Advaita, 4: Alātaśānti)",
         author="Gauḍapāda", category="vedanta-prakarana", tradition="advaita",
         notes="Peter Schreiner's input; variants of the printed editions are given inline as '(x[S:]y)' and in "
               "<note> elements, both kept as in the source (notes in extra.notes)."),
    Text(key="sa_kaivalyopaniSad", work="kaivalya-upanishad", title="Kaivalya Upaniṣad", mode="bare",
         expect=26, expect_note="24 numbered verses plus the starred half-verses 14* and 23*",
         ref_system="verse (Bibliotheca Indica numbering)", category="upanishad", tradition="shaiva",
         notes="Kaivalya Upaniṣad is not in DCS. Bracketed readings '[...]' are alternative readings from the "
               "TITUS version, kept as in the source."),
    Text(key="sa_zivasaMkalpopaniSad", work="shivasankalpa-upanishad", title="Śivasaṃkalpa Upaniṣad",
         prefixes=["ŚSU"], ref=canon, expect=28, expect_note="28 verses (GRETIL numbering)", ref_system="verse",
         category="upanishad", tradition="vedic", notes="Accented text (Ṛgvedic accents kept as given)."),
    Text(key="sa_zivopaniSad", work="shiva-upanishad", title="Śiva Upaniṣad", prefixes=["SU"], ref=canon,
         expect=625, expect_note="7 adhyāyas: 37+31+14+67+52+284+140 = 625 (last number per adhyāya)", ref_system="adhyāya.verse",
         category="upanishad", tradition="shaiva",
         notes="Śivopaniṣad (Grünendahl's input). Not the same text as DCS 'Śira'upaniṣad'. The pada-split "
               "version of each verse given by the contributor in <note> is kept in extra.notes."),
    Text(key="sa_aitareyopaniSad-comm", work="aitareya-upanishad", title="Aitareya Upaniṣad",
         mode="commented", prefixes=["AitUp"], comm_prefixes=["AitUpBh"], mula_bold=True, ref=canon,
         comm_title="Aitareyopaniṣadbhāṣya ascribed to Śaṅkara", comm_author="Śaṅkara (attributed)",
         comm_edition_id="aitareya-upanishad.cm.sa.shankara.gretil", expect=33,
         expect_note="33 mantras (GRETIL/Sansknet numbering adhyāya,khaṇḍa.mantra)",
         ref_system="adhyāya.khaṇḍa.mantra (conventional; DCS's aitareya-upanishad.sa.dcs uses sentence counters)",
         category="upanishad", tradition="vedic",
         notes="Additional mūla edition: DCS has the Aitareya Upaniṣad, but its refs are DCS sentence counters "
               "(141 units) that do not follow mantra numbering; this GRETIL mūla is ingested so that Śaṅkara's "
               "bhāṣya aligns with a mūla edition by conventional ref."),
    Text(key="sa_bRhadAraNyakopaniSadkANva-recension-comm", work="brihadaranyaka-upanishad",
         title="Bṛhadāraṇyaka Upaniṣad (Kāṇva)", mode="commented", prefixes=["BrhUp"],
         comm_prefixes=["BrhUpBh", "BrhUPBh"], mula_bold=True, ref=canon,
         comm_title="Bṛhadāraṇyakopaniṣadbhāṣya ascribed to Śaṅkara", comm_author="Śaṅkara (attributed)",
         comm_edition_id="brihadaranyaka-upanishad.cm.sa.shankara.gretil", expect=434,
         expect_note="GRETIL mūla markers (adhyāya,brāhmaṇa.kaṇḍikā)",
         ref_system="adhyāya.brāhmaṇa.kaṇḍikā (Kāṇva; conventional)", category="upanishad", tradition="vedic",
         notes="Additional mūla edition: DCS refs are sentence counters; this mūla aligns with Śaṅkara's bhāṣya."),
    Text(key="sa_chAndogyopaniSad-comm", work="chandogya-upanishad", title="Chāndogya Upaniṣad",
         mode="commented", prefixes=["ChUp"], comm_prefixes=["ChUpBh"], mula_bold=True, ref=canon,
         comm_title="Chāndogyopaniṣadbhāṣya ascribed to Śaṅkara", comm_author="Śaṅkara (attributed)",
         comm_edition_id="chandogya-upanishad.cm.sa.shankara.gretil", expect=623,
         expect_note="GRETIL mūla markers (prapāṭhaka,khaṇḍa.mantra)",
         ref_system="prapāṭhaka.khaṇḍa.mantra (conventional)", category="upanishad", tradition="vedic",
         notes="Additional mūla edition: DCS refs are sentence counters; this mūla aligns with Śaṅkara's bhāṣya."),
    Text(key="sa_taittirIyopaniSad-zaMkarabhASya", work="taittiriya-upanishad", title="Taittirīya Upaniṣad",
         mode="teicomm", prefixes=["TaittU"], ref=canon,
         comm_title="Taittirīyopaniṣadbhāṣya of Śaṅkara", comm_author="Śaṅkara",
         comm_edition_id="taittiriya-upanishad.cm.sa.shankara.gretil", expect=None,
         ref_system="vallī.anuvāka.section (GRETIL/Andrijanić numbering)", category="upanishad", tradition="vedic",
         notes="Additional mūla edition (DCS refs are sentence counters); TEI-structured file: mūla units carry "
               "xml:id TaittU_v.a.s, Śaṅkara's bhāṣya is in <note type='commentary' target=...>; a bhāṣya note "
               "covering several units gets the first unit's ref and extra.covers."),
    Text(key="sa_zaMkara-kaThopaniSadbhASya", work="katha-upanishad", title="Kaṭha Upaniṣad",
         mode="commented", prefixes=["KaU"], comm_prefixes=["KaUBh"], mula_bold=True, ref=ref_before_slash,
         alt=katha_alt, emit_mula=False,
         comm_title="Kaṭhopaniṣadbhāṣya ascribed to Śaṅkara", comm_author="Śaṅkara (attributed)",
         comm_edition_id="katha-upanishad.cm.sa.shankara.gretil",
         ref_system="vallī(1–6).mantra — same as katha-upanishad.sa.dcs; conventional adhyāya.vallī.mantra in "
                    "extra.alt_refs of the mūla markers",
         category="upanishad", tradition="vedic",
         notes="Only the commentary is ingested: the mūla is in DCS (katha-upanishad.sa.dcs, 120 verses, same "
               "vallī.verse refs as GRETIL's KaU_ markers)."),
    # ------------------------------------------------------------------ Vedānta
    Text(key="sa_bAdarAyaNa-brahmasUtra", work="brahma-sutra", title="Brahmasūtra of Bādarāyaṇa",
         prefixes=["BBs"], ref=canon, expect=545, expect_note="545 sūtras numbered in this file (Śaṅkara's "
         "division has 555; the sūtra division of this sūtra-pāṭha differs, e.g. it has no 2.1.37, 2.2.43-45)",
         ref_system="adhyāya.pāda.sūtra as numbered in this sūtra-pāṭha (545-sūtra division; numbers after a "
                    "differing split do NOT match Śaṅkara's 555-sūtra numbering)", author="Bādarāyaṇa",
         category="darshana-sutra", tradition="vedanta",
         notes="Brahmasūtra sūtra-pāṭha (Sansknet; 'THE TEXT IS NOT PROOF-READ'; converted from a custom "
               "Devanagari encoding, word boundaries often not marked). Not in DCS. The 545-sūtra division "
               "matches the count of Rāmānuja's Śrībhāṣya; the sūtras as divided in Śaṅkara's bhāṣya (555) are "
               "in the separate edition brahma-sutra.sa.gretil-shankara."),
    Text(key="sa_bAdarAyaNa-brahmasUtra-comm", work="brahma-sutra", title="Brahmasūtra of Bādarāyaṇa",
         mode="commented", prefixes=["BBs"], ref=canon, edition_id="brahma-sutra.sa.gretil-shankara",
         expect=555, expect_note="555 sūtras in Śaṅkara's division", author="Bādarāyaṇa",
         comm_title="Brahmasūtrabhāṣya (Śārīrakamīmāṃsābhāṣya) of Śaṅkara", comm_author="Śaṅkara",
         comm_edition_id="brahma-sutra.cm.sa.shankara.gretil",
         ref_system="adhyāya.pāda.sūtra (Śaṅkara's 555-sūtra division)", category="vedanta-bhashya",
         tradition="advaita",
         notes="The sūtras as divided and numbered in Śaṅkara's bhāṣya (555) form the mūla edition "
               "brahma-sutra.sa.gretil-shankara, so that the bhāṣya aligns with it; the separate sūtra-pāṭha file "
               "(brahma-sutra.sa.gretil) uses a 545-sūtra division. 'FN:' paragraphs of the Sansknet input "
               "(editorial footnotes of the printed edition) are kept in extra.notes, not in the commentary text."),
    Text(key="sa_zaMkara-upadezasAhasrI", work="upadeshasahasri", title="Upadeśasāhasrī of Śaṅkara",
         prefixes=["SamUpad"], ref=upadesha, author="Śaṅkara",
         expect=787, expect_note="671 verses (I.1-19, last number per prakaraṇa) + 116 prose paragraphs "
                                 "(II.1-3, numbered continuously)",
         ref_fix={"I.4~2": "I.17.4", "I.16.63~2": "I.16.68"}, prose_refs=r"^II\.",
         notes="Two marker typos in the TEI file are corrected from the running sequence (second 'I,4' between "
               "I,17.3 and I,17.5 -> I.17.4; second 'I,16.63' between I,16.67 and I,16.69 -> I.16.68); the "
               "original marker is kept in extra.source_ref. The prakaraṇa-end colophons carry markers 'I,n' / "
               "'II,n' and are stored as colophon passages with those refs.",
         ref_system="GRETIL markers: I.prakaraṇa.verse = metrical part (padyabandha, 19 prakaraṇas); "
                    "II.prakaraṇa.paragraph = prose part (gadyabandha, 3 prakaraṇas) — Mayeda's critical edition",
         category="vedanta-prakarana", tradition="advaita"),
    Text(key="sa_zaMkara-vivekacuDAmaNi", work="vivekachudamani", title="Vivekacūḍāmaṇi (attributed to Śaṅkara)",
         mode="bare", expect=580, expect_note="c. 580 verses in the common recension",
         ref_system="verse (numbering of the e-text)", author="Śaṅkara (attributed; authorship disputed)",
         category="vedanta-prakarana", tradition="advaita",
         notes="ATTRIBUTION: traditionally ascribed to Śaṅkara; most modern scholars (e.g. P. Hacker, D. Mayeda, "
               "M. Sundaresan) regard it as a later Advaita work by another author — the e-text itself says "
               "'Samkara (attrib.)'. The e-text is not proof-read and its transliteration emulates Nāgarī; "
               "the '&' that ends the first half of many verses is the e-text's half-verse sign and is kept."),
    Text(key="sa_AdizeSa-paramArthasAra", work="paramarthasara-adishesha", title="Paramārthasāra of Ādiśeṣa",
         prefixes=["PAS"], ref=canon, expect=87, expect_note="87 āryās (Danielson's edition)",
         ref_fix={"8~2": "86"},
         notes="The second xml:id 'PAS_8' (between PAS_85 and PAS_87) is a typo in the TEI file; its ref is "
               "corrected to 86 (original kept in extra.source_ref).",
         ref_system="verse", author="Ādiśeṣa", category="vedanta-prakarana", tradition="advaita"),
    Text(key="sa_madhusUdanasarasvatI-siddhAntabindu", work="siddhantabindu", title="Siddhāntabindu of Madhusūdana Sarasvatī",
         mode="prose", author="Madhusūdana Sarasvatī", ref_system="paragraph p<n> (no numbering in the e-text)",
         category="vedanta-prakarana", tradition="advaita", completeness="complete", drop_first_block=True),
    Text(key="sa_mandanamizra-brahmasiddhi", work="brahmasiddhi", title="Brahmasiddhi of Maṇḍana Miśra",
         mode="prose", author="Maṇḍana Miśra", ref_system="paragraph p<n> (kārikā numbers MBs_ kept in extra.source_anchor)",
         category="vedanta-prakarana", tradition="advaita"),
    Text(key="sa_narahari-bodhasAra", work="bodhasara", title="Bodhasāra of Narahari", prefixes=["NBs"],
         ref=canon, author="Narahari", ref_system="GRETIL markers (prakaraṇa.verse; deeper levels where given)",
         category="vedanta-prakarana", tradition="advaita"),
    Text(key="sa_rAmAnuja-vedArthasaMgraha", work="vedartha-sangraha", title="Vedārthasaṃgraha of Rāmānuja",
         prefixes=["RVas"], ref=canon, expect=145, expect_note="145 numbered sections", passage_kind="prose", author="Rāmānuja",
         ref_system="paragraph number (GRETIL/RVas_ numbering of the printed edition's sections)",
         category="vedanta-prakarana", tradition="vishishtadvaita",
         notes="Ishitobi's input; the pada-split version given in <note> elements is kept in extra.notes."),
    Text(key="sa_yAmuna-gItArthasaMgraha", work="gitartha-sangraha-yamuna", title="Gītārthasaṃgraha of Yāmuna",
         prefixes=["YGas"], ref=canon, expect=32, expect_note="32 verses", author="Yāmuna",
         ref_system="verse", category="vedanta-prakarana", tradition="vishishtadvaita"),
    Text(key="sa_yAmuna-Izvarasiddhi", work="ishvara-siddhi-yamuna", title="Īśvarasiddhi of Yāmuna",
         prefixes=["YIs"], ref=canon, author="Yāmuna", ref_system="GRETIL unit number (verses; prose between "
         "verses as .p units)", category="vedanta-prakarana", tradition="vishishtadvaita"),
    Text(key="sa_yAmuna-Atmasiddhi", work="atma-siddhi-yamuna", title="Ātmasiddhi of Yāmuna (with Siddhāñjana)",
         mode="prose", author="Yāmuna", ref_system="paragraph p<n> (no numbering in the e-text)",
         category="vedanta-prakarana", tradition="vishishtadvaita", drop_first_block=False,
         notes="Sansknet input of the Siddhitraya edition with the Siddhāñjana commentary; mūla and commentary "
               "are not distinguished reliably in the e-text, so the whole is ingested as paragraphs."),
    Text(key="sa_yAmuna-stotraratna", work="stotraratna", title="Stotraratna of Yāmuna", prefixes=["YStr"],
         ref=canon, expect=64, expect_note="64 numbered verses in the file (editions count 65-70 with the "
         "concluding verses, which this e-text does not contain)", author="Yāmuna (Āḷavantār)",
         ref_system="verse", category="stotra", tradition="sri-vaishnava"),
    Text(key="sa_yAmuna-catuHzlokI", work="chatuhshloki-yamuna", title="Catuḥślokī of Yāmuna", prefixes=["YCs"],
         ref=canon, expect=4, expect_note="4 verses", author="Yāmuna", ref_system="verse",
         category="stotra", tradition="sri-vaishnava"),
    Text(key="sa_mAdhva-anuvyAkhyAna", work="anuvyakhyana", title="Anuvyākhyāna of Madhva", prefixes=["MAnuv"],
         ref=canon, author="Madhva (Ānandatīrtha)", ref_system="adhyāya.pāda.verse (of the Brahmasūtra)",
         category="vedanta-bhashya", tradition="dvaita"),
    Text(key="sa_mAdhva-mahAbhAratatAtparyanirNaya", work="mahabharata-tatparya-nirnaya",
         title="Mahābhāratatātparyanirṇaya of Madhva", mode="bare", bare_levels=2, author="Madhva (Ānandatīrtha)",
         ref_system="adhyāya.verse (GRETIL's '| 1.1 |' numbers)", bare_danda_lines=True,
         footnote_rx=r"^\d{1,3}\s+(?:[A-ZĀĪŪṚŚṢḤṆ\"'(]|[a-z]+\.\s)",
         stop_at=r"^cdlxix\.|Śrī Yamakabhāratam", expect=5004,
         expect_note="32 adhyāyas, 5,004 verses (sum of the last verse number per adhyāya in the file)",
         notes="The e-text (Dvaita.net) contains scanning/encoding debris (e.g. 'Ḹ' for vowels, split syllables "
               "'j ñāna', stray page numbers); kept as is. The appended Yamakabhārata is not ingested.",
         category="vedanta-itihasa", tradition="dvaita", drop_first_block=False),
]

EXTRA_INGESTERS: list = []
