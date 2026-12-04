"""Per-text configuration for the GRETIL ingest (see ananta.ingest.gretil).

Every entry names the GRETIL TEI file, the Ananta work id (DCS ids are reused where the work
exists in DCS), the segmentation mode, the reference prefixes found in the file and how they map
to the work's standard citation.  `expect` is the verse/sūtra count we expect from the printed
edition or from GRETIL's own numbering; validation compares against it.
"""
from __future__ import annotations

import re

from .gretil import AUTO, Stream, Text, dotted, katha_alt, ref_before_slash


def canon(num: str) -> str:
    """'01.01.001' -> '1.1.1', '1,2.3' -> '1.2.3'; non-numeric components are kept, minus leading zeros
    ('066ā' -> '66ā')."""
    parts = [p for p in re.split(r"[.,:]", num) if p != ""]
    return ".".join(str(int(p)) if p.isdigit() else re.sub(r"^0+(?=\d)", "", p) for p in parts)


def canon_slash(num: str) -> str:
    return canon(num.split("/")[0])


def strip_star(num: str) -> str:
    return canon(num.rstrip("*"))


def brahmapurana(num: str) -> str:
    return canon(num.split("/")[0])


def upadesha(num: str) -> str:
    # 'I,1.1' -> 'I.1.1' (GRETIL: I = metrical part, 19 prakaraṇas; II = prose part, 3 prakaraṇas)
    return canon(num)


def agni(num: str) -> str:
    # 'AP_*6.039' = verses of the pariśiṣṭa (appendix chapters printed from one manuscript only)
    return "parisista." + canon(num[1:]) if num.startswith("*") else canon(num)


def samaveda(num: str) -> str:
    # '1 2 2 0901' = ārcika prapāṭhaka ardha daśati(2 digits)+verse(2 digits)
    a, p, h, *rest = num.split()
    dv = "".join(rest)
    return f"{int(a)}.{int(p)}.{int(h)}.{int(dv[:2])}.{int(dv[2:])}"


def bhp(num: str) -> str:
    # 'BhP_01.01.001*' (* = verse in a long metre with $ & % pāda marks), 'BhP_01.01.006/0' (speaker line
    # before verse 6, joined to it)
    return canon(num.split("/")[0].rstrip("*"))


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
         notes="ATTRIBUTION: traditionally ascribed to Śaṅkara; most modern scholars (e.g. P. Hacker, S. Mayeda, "
               "V. Sundaresan) regard it as a later Advaita work by another author — the e-text itself says "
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
         mode="prose", prefixes=["MBs"], page_rx=r"\[KKS_(\d+)\]", author="Maṇḍana Miśra",
         ref_system="paragraph p<n> (kārikā numbers 'MBs_' in extra.source_anchor)",
         category="vedanta-prakarana", tradition="advaita",
         notes="Kārikās and Maṇḍana's own prose vṛtti are kept as separate passages in reading order. The "
               "page tokens '[KKS_n]' of Kuppuswami Sastri's edition are moved out of the text into "
               "extra.printed_pages."),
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
               "'j ñāna', stray page numbers); kept as is and flagged in extra.quality. The appended "
               "Yamakabhārata is not ingested.",
         quality_rx=r"Ḹ|ḹ|\bj ñ|ṇs|(?:^|\s)[ivxlc]+\.\S",
         quality_note="encoding/scanning damage in the source e-text (e.g. 'Ḹ' for 'ā', split 'j ñ', 'ṇs' for "
                      "'ś', page numbers fused to words); text kept as given",
         category="vedanta-itihasa", tradition="dvaita", drop_first_block=False),

    # ------------------------------------------------------------------ Purāṇas
    Text(key="sa_agnipurANa", work="agni-purana", title="Agnipurāṇa", prefixes=["AP"], padas=True, ref=agni,
         chapter_cue_rx=r"^\s*%\s*[Cc]hapter\s*\{(\d+)\}\s*:?\s*$",
         drop_rx=r"^\s*(?::n|:p\s*\d+|%\s*[Cc]hapter\s*\{\d+\}\s*:?)\s*$", strip_rx=r"^:[eśs]\s+",
         block_note_rx=r"^\d+\s+\S|pustaka", group_l=False,
         strip_prefixes=["rutaAP"], expect=AUTO, ref_system="adhyāya.śloka (Ānandāśrama edition numbering)",
         category="purana-maha", tradition="general",
         notes="Ingested because the DCS edition (agni-purana.sa.dcs) covers only 25 chapters (610 passages); "
               "GRETIL's file (Takashima's input of the Ānandāśrama ed.) is complete. Half-verse markers "
               "AP_n.nab/AP_n.ncd are joined into one verse passage. The opening table of contents "
               "(anukramaṇikā) is kept as prose passages. The e-text carries the printed edition's apparatus: "
               "footnote paragraphs ('1 ... iti kha, ga ... pāṭhaḥ') are kept in extra.notes of the preceding "
               "verse, the footnote numbers '(1)' inside verses are kept as given; the contributor's codes "
               "':n', ':p <page>', '% chapter {n}' (lines) and ':e ', ':ś ' (line-initial) are removed."),
    Text(key="sa_zivapurANabooks-1-and-7", work="shiva-purana", title="Śivapurāṇa (Vidyeśvara- and Vāyavīyasaṃhitā)",
         prefixes=["ŚivP"], padas=True, ref=canon, expect=AUTO, completeness="partial",
         ref_system="saṃhitā[.part].adhyāya.śloka (1 = Vidyeśvarasaṃhitā; 7.1/7.2 = Vāyavīyasaṃhitā "
                    "pūrva/uttara bhāga)",
         category="purana-maha", tradition="shaiva", ref_fix={"7.2.831": "7.2.8.31"},
         notes="Books 1 and 7 only (all that GRETIL has). Ingested because DCS has only 42 passages "
               "(Dharmasaṃhitā 4). Half-verse markers ab/cd are joined into one verse passage. The marker "
               "'ŚivP_7.2.831' (between 7.2.8.30 and 7.2.8.32) is a typo; its ref is corrected to 7.2.8.31 "
               "(original kept in extra.source_ref)."),
    Text(key="sa_bhAgavatapurANa", work="bhagavata-purana", title="Bhāgavatapurāṇa", prefixes=["BhP"], ref=bhp,
         strip_rx=r"^BhP_[0-9.]+/0\s+",
         expect=AUTO, ref_system="skandha.adhyāya.śloka",
         category="purana-maha", tradition="vaishnava",
         notes="Ingested because the DCS edition stops at 11.21 (5,014 passages); GRETIL's file is complete "
               "(12 skandhas). '$', '&', '%' inside long-metre verses are GRETIL's pāda marks, kept as given; "
               "the token 'BhP_x/0' before speaker lines is removed and the speaker line joined to verse x. "
               "Where the file repeats verse numbers (e.g. a second run of 3.32.22-...), the repeats are "
               "stored as '<ref>~2' (source numbering, not corrected). Some long-metre lines are "
               "duplicated in the source file and kept as given."),
    Text(key="sa_garuDapurANa", work="garuda-purana", title="Garuḍapurāṇa", prefixes=["GarP"], ref=canon,
         expect=AUTO, ref_system="khaṇḍa.adhyāya.śloka (1 = ācārakāṇḍa, 2 = pretakalpa/dharmakāṇḍa, 3 = brahmakāṇḍa)",
         category="purana-maha", tradition="vaishnava",
         notes="Ingested because the DCS edition stops at 1.169; GRETIL's file has all khaṇḍas."),
    Text(key="sa_narasiMhapurANa", work="narasimha-purana", title="Narasiṃhapurāṇa", prefixes=["NsP"], padas=True,
         ref=canon, expect=AUTO, ref_system="adhyāya.śloka", category="purana-upa", tradition="vaishnava",
         notes="Ingested because DCS has only 35 passages of this work; GRETIL's file has all 68 adhyāyas."),
    Text(key="sa_mArkaNDeyapurANa1-93", work="markandeya-purana", title="Mārkaṇḍeyapurāṇa (adhyāyas 1-93)",
         prefixes=["MarkP"], ref=canon, expect=AUTO, completeness="partial",
         ref_system="adhyāya.śloka (Venkateshvara/Bombay edition numbering as in GRETIL)",
         category="purana-maha", tradition="general",
         notes="Adhyāyas 1-93 only. Includes the Devīmāhātmya (adhyāyas 81-93), of which DCS "
               "(devi-mahatmya.sa.dcs) has only 15 passages; the Devīmāhātmya is not split out as a separate "
               "edition here — cite it as Mārkaṇḍeya 81-93."),
    Text(key="sa_brahmapurANa-1-246", work="brahma-purana", title="Brahmapurāṇa", prefixes=["BrP"], padas=True,
         ref=brahmapurana, expect=AUTO, ref_system="adhyāya.śloka (Schreiner/Söhnen numbering)",
         category="purana-maha", tradition="general",
         notes="Sub-line markers 'BrP_n.n/k' are joined into one verse passage."),
    Text(key="sa_brahmANDapurANa", work="brahmanda-purana", title="Brahmāṇḍapurāṇa", prefixes=["BndP"], ref=canon,
         expect=AUTO, ref_system="bhāga.adhyāya.śloka", category="purana-maha", tradition="general"),
    Text(key="sa_nAradapurANa", work="narada-purana", title="Nāradapurāṇa", prefixes=["NarP"], ref=canon,
         expect=AUTO, ref_system="bhāga.adhyāya.śloka", category="purana-maha", tradition="vaishnava"),
    Text(key="sa_vAmanapurANa1-69", work="vamana-purana", title="Vāmanapurāṇa (adhyāyas 1-69)", prefixes=["VamP"],
         ref=canon, expect=AUTO, ref_system="adhyāya.śloka", category="purana-maha", tradition="vaishnava",
         completeness="partial"),
    Text(key="sa_vAmanapurANasaromAhAtmya", work="vamana-purana-saromahatmya",
         title="Saromāhātmya of the Vāmanapurāṇa", prefixes=["VamPSm"], ref=canon, expect=AUTO,
         ref_system="adhyāya.śloka (of the Saromāhātmya)", category="purana-mahatmya", tradition="vaishnava"),
    Text(key="sa_devIgItA", work="devi-gita", title="Devīgītā (Devībhāgavatapurāṇa 7.31-40)", prefixes=["Dg"],
         alt_prefixes={"DbhP": "devi-bhagavata-purana"}, ref=canon, expect=AUTO,
         ref_system="adhyāya.śloka of the Devīgītā (extra.alt_refs gives Devībhāgavata skandha.adhyāya.śloka)",
         category="gita", tradition="shakta",
         notes="GRETIL has only the Devīgītā from the Devībhāgavatapurāṇa; each verse carries both numberings."),
    Text(key="sa_mokSopAya", work="mokshopaya", title="Mokṣopāya (Yogavāsiṣṭha, early Kashmirian recension)",
         prefixes=["MU"], strip_prefixes=["MT"], ref=canon, expect=AUTO,
         ref_system="prakaraṇa.sarga.śloka (Mokṣopāya critical edition)", category="vedanta-itihasa",
         tradition="advaita",
         notes="The Mokṣopāya is the Kashmirian recension of the text later known as the Yogavāsiṣṭha; it is "
               "stored as its own work id. Tokens 'MT_' refer to the Mokṣopāyaṭīkā and are removed from the "
               "verse text."),

    # ------------------------------------------------------------------ Stotras and devotional poetry
    Text(key="sa_zaMkara-saundaryalaharI", work="saundaryalahari", title="Saundaryalaharī",
         prefixes=["Saul"], ref=canon, expect=AUTO, author="attributed to Śaṅkara", ref_system="verse",
         category="stotra", tradition="shakta",
         notes="Ascribed to Śaṅkara by tradition (the attribution is doubted by modern scholarship). The "
               "pada-split version given in <note type='analysis'> is kept in extra.notes."),
    Text(key="sa_zivamahimnastava", work="shiva-mahimna-stotra", title="Śivamahimnastava",
         prefixes=["Smst", "Smstadd"], prefix_ref={"Smstadd": "add."}, ref=canon, expect=AUTO,
         author="Puṣpadanta (traditional ascription)",
         ref_system="verse (Brown's edition); 'add.<n>' = additional verses found in all MSS but not in the "
                    "Māndhātā inscription (Brown's pariśiṣṭa)",
         category="stotra", tradition="shaiva",
         notes="W. Norman Brown's edition (1965), based on the Amareśvara temple inscription; the pada-split "
               "version in <note type='analysis'> is kept in extra.notes."),
    Text(key="sa_utpaladeva-zivastotrAvali", work="shivastotravali", title="Śivastotrāvalī of Utpaladeva",
         prefixes=["UtSst"], ref=canon, expect=AUTO, author="Utpaladeva", ref_system="stotra.verse",
         category="stotra", tradition="kashmir-shaiva",
         notes="Each of the 20 stotras is a section of this work (ref stotra.verse). '&' marks the half-verse "
               "boundary in this e-text and is kept as given."),
    Text(key="sa_bhaTTanArAyaNa-stavacintAmaNi", work="stavacintamani", title="Stavacintāmaṇi of Bhaṭṭanārāyaṇa",
         prefixes=["BhStc"], ref=canon, expect=AUTO, skip_xmlid_rx=r"-paus$", author="Bhaṭṭanārāyaṇa",
         ref_system="verse", category="stotra", tradition="kashmir-shaiva",
         notes="The file gives the text twice: with pāda markup (ingested) and as a 'pausa' version with "
               "sandhi resolved (xml:id BhStc_n-paus, not ingested)."),
    Text(key="sa_cakrapANinAtha-bhAvopahArastotra", work="bhavopahara-stotra",
         title="Bhāvopahārastotra of Cakrapāṇinātha", mode="commented", prefixes=["CakBhst"], xmlid_markers=True,
         ref=canon, expect=AUTO, author="Cakrapāṇinātha",
         comm_title="Vivaraṇa on the Bhāvopahārastotra (Ramyadeva Bhaṭṭa)", comm_author="Ramyadeva Bhaṭṭa",
         comm_edition_id="bhavopahara-stotra.cm.sa.ramyadeva.gretil",
         ref_system="verse", category="stotra", tradition="kashmir-shaiva",
         notes="Mūla verses are the <lg xml:id='CakBhst_n'> elements; all other text up to the next verse is "
               "Ramyadeva's Vivaraṇa on verse n ('intro' = before verse 1). '&' marks the half-verse boundary in "
               "the e-text; \\var{...} apparatus macros are kept as given."),
    Text(key="sa_jJAnazambhu-zivapUjAstava", work="shivapujastava", title="Śivapūjāstava of Jñānaśambhu",
         prefixes=["JsSpst"], ref=canon, expect=AUTO, author="Jñānaśambhu", ref_system="verse",
         category="stotra", tradition="shaiva"),
    Text(key="sa_kalhaNa-ardhanarIzvarastotra", work="ardhanarishvara-stotra-kalhana",
         title="Ardhanārīśvarastotra of Kalhaṇa", prefixes=["ANS"], ref=canon, expect=AUTO, author="Kalhaṇa",
         corresp_key="rajatarangini", ref_system="verse (Slaje's edition)", category="stotra", tradition="shaiva",
         notes="Verses that also occur as maṅgala verses of the Rājataraṅgiṇī carry extra.alt_refs.rajatarangini "
               "(from the file's @corresp)."),
    Text(key="sa_kAlidAsa-zyAmalAdaNDaka", work="shyamala-dandaka", title="Śyāmalādaṇḍaka",
         mode="prose", author="attributed to Kālidāsa", ref_system="passage p<n> (no numbering in the e-text)",
         category="stotra", tradition="shakta"),
    Text(key="sa_rAghavacaitanya-mahAgaNapatistotra-comm", work="mahaganapati-stotra",
         title="Mahāgaṇapatistotra of Rāghavacaitanya", mode="commented", prefixes=["RMgan"], ref=canon,
         expect=AUTO, author="Rāghavacaitanya",
         comm_title="Ṭippaṇī on the Mahāgaṇapatistotra (by a disciple of Rāghavacaitanya)",
         comm_author="a disciple of Rāghavacaitanya",
         comm_edition_id="mahaganapati-stotra.cm.sa.tippani.gretil", ref_system="verse",
         category="stotra", tradition="ganapatya"),
    Text(key="sa_laGkezvara-zivastuti", work="shivastuti-lankeshvara", title="Śivastuti of Laṅkeśvara",
         prefixes=["LSiv"], ref=canon, expect=AUTO, author="Laṅkeśvara (Rāvaṇa, traditional ascription)",
         ref_system="verse", category="stotra", tradition="shaiva"),
    Text(key="sa_avadhUtasiddha-bhagavadbhaktistotra", work="bhagavadbhakti-stotra",
         title="Bhagavadbhaktistotra of Avadhūtasiddha", prefixes=["AvBhBhS"], ref=canon, expect=AUTO,
         author="Avadhūtasiddha", ref_system="verse", category="stotra", tradition="kashmir-shaiva"),
    Text(key="sa_abhinavagupta-kramastotra", work="kramastotra-abhinavagupta", title="Kramastotra of Abhinavagupta",
         prefixes=["AgKs"], ref=canon, expect=AUTO, author="Abhinavagupta", ref_system="verse",
         category="stotra", tradition="kashmir-shaiva"),
    Text(key="sa_abhinavagupta-anuttarASTikA", work="anuttarashtika", title="Anuttarāṣṭikā of Abhinavagupta",
         prefixes=["AgAna"], ref=canon, expect=8, expect_note="8 verses", author="Abhinavagupta",
         ref_system="verse", category="stotra", tradition="kashmir-shaiva"),
    Text(key="sa_kSemarAja-bhairavAnukaraNastotra", work="bhairavanukarana-stotra",
         title="Bhairavānukaraṇastotra of Kṣemarāja", prefixes=["KsBhAS"], ref=canon, expect=AUTO,
         author="Kṣemarāja", ref_system="verse", category="stotra", tradition="kashmir-shaiva"),
    Text(key="sa_appayadIkSita-vairAgyazatakam", work="vairagya-shataka-appayya",
         title="Vairāgyaśataka of Appayya Dīkṣita", prefixes=["AppVs"], ref=canon, expect=AUTO,
         author="Appayya Dīkṣita", ref_system="verse", category="stotra", tradition="advaita"),
    Text(key="sa_prabodhAnandasarasvatI-caitanyacandrAmRta", work="chaitanya-chandramrita",
         title="Caitanyacandrāmṛta of Prabodhānanda Sarasvatī", mode="bare", bare_alt_key="thematic-order",
         drop_first_block=True, expect=AUTO, author="Prabodhānanda Sarasvatī",
         ref_system="verse (running numbers of the editions; the bracketed number of the twelve-theme "
                    "arrangement is in extra.alt_refs.thematic-order)",
         category="stotra", tradition="gaudiya-vaishnava"),
    Text(key="sa_nArAyaNabhaTTa-nArAyaNIya", work="narayaniyam", title="Nārāyaṇīyam of Nārāyaṇa Bhaṭṭa",
         prefixes=["Nar"], ref=canon, expect=AUTO, author="Nārāyaṇa Bhaṭṭa (Melpattūr)",
         ref_system="skandha.daśaka.verse (GRETIL numbering)", category="stotra", tradition="vaishnava"),

    # ------------------------------------------------------------------ Pratyabhijñā / Trika / Krama
    Text(key="sa_utpaladeva-IzvarapratyabhijJAkArikA-with-vRtti", work="ishvarapratyabhijna-karika",
         title="Īśvarapratyabhijñākārikā of Utpaladeva", mode="commented", prefixes=["Ipk"], xmlid_markers=True,
         ref=canon, expect=AUTO, author="Utpaladeva",
         comm_title="Īśvarapratyabhijñāvṛtti (Utpaladeva's own vṛtti)", comm_author="Utpaladeva",
         comm_edition_id="ishvarapratyabhijna-karika.cm.sa.utpaladeva-vritti.gretil",
         ref_system="adhikāra.āhnika.kārikā", category="darshana-shaiva", tradition="kashmir-shaiva",
         notes="Kārikās are the <lg xml:id='Ipk_a.ā.k'> elements; the 'Ipv:' paragraphs following a kārikā are "
               "Utpaladeva's vṛtti on it (the vṛtti survives only for part of the work)."),
    Text(key="sa_kSemarAja-pratyabhijJAhRdaya", work="pratyabhijnahridaya", title="Pratyabhijñāhṛdaya of Kṣemarāja",
         mode="prose", author="Kṣemarāja", ref_system="block p<n> (sūtras and Kṣemarāja's auto-commentary are not "
         "separated in the e-text; the bracketed '[n]' numbers of the e-text are kept in the text)",
         category="darshana-shaiva", tradition="kashmir-shaiva", completeness="complete"),
    Text(key="sa_vijJAnabhairava", work="vijnanabhairava", title="Vijñānabhairava", mode="bare", expect=AUTO,
         ref_system="verse", category="tantra-shaiva", tradition="kashmir-shaiva"),
    Text(key="sa_abhinavagupta-paramArthasAra", work="paramarthasara-abhinavagupta",
         title="Paramārthasāra of Abhinavagupta", mode="bare", expect=AUTO, author="Abhinavagupta",
         ref_system="verse", category="darshana-shaiva", tradition="kashmir-shaiva"),
    Text(key="sa_abhinavagupta-paramArthasAra-comm", work="paramarthasara-abhinavagupta",
         title="Paramārthasāra of Abhinavagupta", mode="bare", expect=AUTO, author="Abhinavagupta",
         edition_id="paramarthasara-abhinavagupta.sa.gretil-yogaraja", loose_as_commentary=True,
         bare_require_bold=True,
         comm_title="Paramārthasāravivṛti of Yogarāja", comm_author="Yogarāja",
         comm_edition_id="paramarthasara-abhinavagupta.cm.sa.yogaraja.gretil",
         ref_system="verse", category="darshana-shaiva", tradition="kashmir-shaiva",
         notes="Kārikās are the bold (<lg rend='bold'>) verses with '// n //' numbers; all other text after "
               "kārikā n up to the next kārikā (including Yogarāja's closing '// n //') is taken as his vivṛti on "
               "n, his own maṅgala verses as 'intro' (the mūla text as printed with the vivṛti is "
               "kept as a separate edition, since its readings may differ from the stand-alone text)."),
    Text(key="sa_abhinavagupta-bodhapaJcadazikA", work="bodhapanchadashika", title="Bodhapañcadaśikā of Abhinavagupta",
         prefixes=["AgBpd"], ref=canon, expect=AUTO, author="Abhinavagupta", ref_system="verse",
         category="darshana-shaiva", tradition="kashmir-shaiva"),
    Text(key="sa_parAtriMzikA", work="paratrimshika", title="Parātriṃśikā", mode="bare", expect=AUTO,
         ref_system="verse", category="tantra-shaiva", tradition="kashmir-shaiva",
         notes="Root text only (without Abhinavagupta's Vivaraṇa)."),
    Text(key="sa_bhUtirAja-svabodhasiddhi", work="svabodhasiddhi", title="Svabodhasiddhi of Bhūtirāja", mode="bare",
         expect=AUTO, author="Bhūtirāja", ref_system="verse", category="darshana-shaiva", tradition="kashmir-shaiva",
         drop_first_block=True),
    Text(key="sa_kSemarAja-bodhavilAsa", work="bodhavilasa", title="Bodhavilāsa of Kṣemarāja", mode="bare",
         expect=AUTO, author="Kṣemarāja", ref_system="verse", category="darshana-shaiva", tradition="kashmir-shaiva",
         drop_first_block=True),
    Text(key="sa_vAmanadatta-svabodhodayamaJjarI", work="svabodhodayamanjari",
         title="Svabodhodayamañjarī of Vāmanadatta", mode="bare", expect=AUTO, author="Vāmanadatta",
         ref_system="verse", category="darshana-shaiva", tradition="kashmir-shaiva", drop_first_block=True),
    Text(key="sa_abhinavagupta-paryantapaJcAzikA", work="paryantapanchashika",
         title="Paryantapañcāśikā of Abhinavagupta", mode="bare", expect=AUTO, author="Abhinavagupta",
         ref_system="verse", category="darshana-shaiva", tradition="kashmir-shaiva"),
    Text(key="sa_AdyanAtha-anuttaraprakAzapaJcAzikA", work="anuttaraprakasha-panchashika",
         title="Anuttaraprakāśapañcāśikā of Ādyanātha", prefixes=["Aprp"], ref=canon, expect=AUTO,
         author="Ādyanātha", ref_system="verse ('1add' = additional verse)", category="darshana-shaiva",
         tradition="kashmir-shaiva"),
    Text(key="sa_utpaladeva-ajaDapramAtRsiddhi", work="ajadapramatrsiddhi", title="Ajaḍapramātṛsiddhi of Utpaladeva",
         prefixes=["UtAjp"], ref=canon, expect=AUTO, author="Utpaladeva", ref_system="verse",
         category="darshana-shaiva", tradition="kashmir-shaiva"),
    Text(key="sa_mAlinIvijayottaratantra", work="malinivijayottara-tantra", title="Mālinīvijayottaratantra",
         mode="linestart", linestart_rx=r"^(?P<num>\d+\.\d+)(?P<pada>[a-h]{1,2})?:\s*(?P<text>.*)$", ref=canon,
         expect=AUTO, ref_system="adhikāra.śloka (pāda labels 'ab'/'cd' of the e-text in extra.source_anchor)",
         category="tantra-shaiva", tradition="kashmir-shaiva",
         notes="Each line of the e-text starts with its reference ('1.1ab: ...'); the lines of one śloka are "
               "joined into one verse passage."),
    # ------------------------------------------------------------------ Darśana sūtras
    Text(key="sa_jaimini-mImAMsAsUtra", work="mimamsa-sutra", title="Mīmāṃsāsūtra of Jaimini", prefixes=["Jaim"],
         ref=canon, expect=AUTO, author="Jaimini", ref_system="adhyāya.pāda.sūtra",
         category="darshana-sutra", tradition="purva-mimamsa",
         notes="DCS has Śabara's bhāṣya only up to 1.3.35 (mimamsa-sutra-shabara-bhashya); this is the complete "
               "sūtra-pāṭha (12 adhyāyas)."),
    Text(key="sa_kapila-sAMkhyasUtra", work="samkhya-sutra", title="Sāṃkhyasūtra (Sāṃkhyapravacanasūtra)",
         prefixes=["KapSs"], strip_prefixes=["Tats"], ref=canon, expect=AUTO, author="ascribed to Kapila",
         stop_at=r"^Tattvasamāsasūtrāṇi", ref_system="adhyāya.sūtra",
         category="darshana-sutra", tradition="samkhya",
         notes="Sansknet input (converted from a custom Devanagari encoding; not proof-read). The bracketed topic "
               "headings after the sūtras are kept as heading passages. The appended Tattvasamāsa is ingested "
               "as its own edition (tattvasamasa.sa.gretil)."),
    Text(key="sa_kapila-sAMkhyasUtra", work="tattvasamasa", title="Tattvasamāsasūtra",
         prefixes=["Tats"], ref=canon, expect=AUTO, author="ascribed to Kapila", start_at=r"^Tattvasamāsasūtrāṇi",
         ref_system="pāda.sūtra (as numbered in the Sansknet e-text)", category="darshana-sutra",
         tradition="samkhya", drop_first_block=False,
         notes="Taken from the end of GRETIL's Sāṃkhyasūtra file, where it is appended."),

    # ------------------------------------------------------------------ Śaiva tantras / āgamas
    Text(key="sa_svacchandatantra", work="svacchanda-tantra", title="Svacchandatantra", prefixes=["SvaT"],
         ref=canon, expect=AUTO, ref_system="paṭala.śloka", category="tantra-shaiva", tradition="shaiva"),
    Text(key="sa_kiraNatantra1-6", work="kirana-tantra", title="Kiraṇatantra (paṭalas 1-6)", mode="commented",
         prefixes=["KirT"], xmlid_markers=True, padas=True, ref=canon, expect=AUTO, completeness="partial",
         comm_title="Kiraṇavṛtti of Bhaṭṭa Rāmakaṇṭha", comm_author="Bhaṭṭa Rāmakaṇṭha",
         comm_edition_id="kirana-tantra.cm.sa.ramakantha.gretil", ref_system="paṭala.śloka ('0.n' = Rāmakaṇṭha's "
         "opening verses)", category="tantra-shaiva", tradition="shaiva-siddhanta",
         notes="Vidyāpāda paṭalas 1-6 with Rāmakaṇṭha's vṛtti (Goodall's edition). Mūla verses are the "
               "<lg xml:id='KirT_p.n'> elements; the following 'Vṛtti:' paragraphs are the commentary."),
    Text(key="sa_sArdhatrizatikAlottarAgama", work="sardhatrishatikalottara",
         title="Sārdhatriśatikālottarāgama", prefixes=["Stk"], ref=canon, expect=AUTO,
         ref_system="paṭala.śloka", category="tantra-shaiva", tradition="shaiva-siddhanta"),
    Text(key="sa_kubjikamatatantra", work="kubjikamata-tantra", title="Kubjikāmatatantra", prefixes=["KubjT"],
         ref=canon, expect=AUTO, ref_system="paṭala.śloka (Goudriaan/Schoterman edition)",
         category="tantra-shakta", tradition="kaula"),
    Text(key="sa_vINAzikhatantra", work="vinashikha-tantra", title="Vīṇāśikhatantra", prefixes=["VT"], ref=canon,
         expect=AUTO, ref_system="śloka (Goudriaan's edition)", category="tantra-shaiva", tradition="shaiva"),
    # ------------------------------------------------------------------ Pāñcarātra / Vaikhānasa saṃhitās
    Text(key="sa_bhRgusaMhitA", work="bhrigu-samhita-vaikhanasa", title="Bhṛgusaṃhitā (Vaikhānasa)",
         prefixes=["BhS"], ref=canon, expect=AUTO, ref_system="adhyāya.śloka", category="agama-vaishnava",
         tradition="vaikhanasa"),
    Text(key="sa_pauSkarasaMhitA-27-43", work="paushkara-samhita", title="Pauṣkarasaṃhitā (adhyāyas 27-43)",
         prefixes=["Paus"], ref=canon, expect=AUTO, completeness="partial", ref_system="adhyāya.śloka",
         category="agama-vaishnava", tradition="pancharatra"),
    Text(key="sa_prakAzasaMhitA", work="prakasha-samhita", title="Prakāśasaṃhitā", prefixes=["PS"], ref=canon,
         expect=AUTO, ref_system="part.adhyāya.śloka", category="agama-vaishnava", tradition="pancharatra"),
    Text(key="sa_viSvaksenasaMhitA", work="vishvaksena-samhita", title="Viṣvaksenasaṃhitā", prefixes=["Vis"],
         ref=canon, expect=AUTO, ref_system="adhyāya.śloka", category="agama-vaishnava", tradition="pancharatra"),
    Text(key="sa_jJAnAmRtasArasaMhitA", work="jnanamritasara-samhita",
         title="Jñānāmṛtasārasaṃhitā (Nāradapañcarātra)", prefixes=["Jss"], ref=canon, expect=AUTO,
         ref_system="rātra.adhyāya.śloka", category="agama-vaishnava", tradition="pancharatra"),
    # ------------------------------------------------------------------ Gauḍīya Vaiṣṇava
    Text(key="sa_rUpagosvAmin-haribhaktirasAmRtasindhu", work="bhakti-rasamrita-sindhu",
         title="Bhaktirasāmṛtasindhu of Rūpa Gosvāmin", prefixes=["RBhrs"], ref=canon, expect=AUTO,
         author="Rūpa Gosvāmin", ref_system="vibhāga.laharī.verse", category="bhakti-shastra",
         tradition="gaudiya-vaishnava",
         notes="Verses are numbered; the prose passages between them (Rūpa's own glosses and quotation "
               "headings) are stored as prose passages after the preceding verse."),
    Text(key="sa_rUpagosvAmin-laghubhAgavatAmRta", work="laghu-bhagavatamrita",
         title="Laghubhāgavatāmṛta of Rūpa Gosvāmin", prefixes=["Lbh"], ref=canon, expect=AUTO,
         author="Rūpa Gosvāmin", ref_system="khaṇḍa.section.verse (GRETIL numbering)", category="bhakti-shastra",
         tradition="gaudiya-vaishnava"),
    Text(key="sa_brahmasaMhitA-5-comm", work="brahma-samhita", title="Brahmasaṃhitā (adhyāya 5)",
         mode="commented", prefixes=["BrS"], ref=canon, expect=AUTO, completeness="partial",
         comm_title="Digdarśanī ṭīkā of Jīva Gosvāmin on the Brahmasaṃhitā", comm_author="Jīva Gosvāmin",
         comm_edition_id="brahma-samhita.cm.sa.jiva.gretil", ref_system="adhyāya.verse",
         category="bhakti-shastra", tradition="gaudiya-vaishnava"),
    Text(key="sa_kezavakAzmIri-kramadIpikA", work="kramadipika", title="Kramadīpikā of Keśava Kāśmīri",
         mode="commented", prefixes=["Krd"], comm_prefixes=["KrdC"], ref=canon, expect=AUTO,
         author="Keśava Kāśmīri", comm_title="Vivaraṇa of Govinda Bhaṭṭācārya on the Kramadīpikā",
         comm_author="Govinda Bhaṭṭācārya (Vidyāvinoda)", comm_edition_id="kramadipika.cm.sa.govinda.gretil",
         ref_system="paṭala.verse", category="agama-vaishnava", tradition="vaishnava"),
    Text(key="sa_rUpagosvAmin-padyAvalI", work="padyavali", title="Padyāvalī of Rūpa Gosvāmin", mode="bare",
         bare_levels=1, expect=AUTO, author="Rūpa Gosvāmin (compiler)", ref_system="verse (running number)",
         bare_tail_rx=r"(?:\s+[^\d\s|/(][^|/]{0,60}\|{1,2})?(?:\s*\([^)]{1,100}\))?",
         category="kavya-anthology", tradition="gaudiya-vaishnava",
         notes="Verse numbers as in the e-text (it has no 108-109). Where the attribution follows the number on "
               "the same line ('||32|| tasyaiva || (CC 3.20.21)') it is split off into its own passage after "
               "the verse, like the attributions on separate lines."),
    Text(key="sa_jIvagosvAmin-rAdhAkRSNArcanadIpikA", work="radhakrishnarcana-dipika",
         title="Rādhākṛṣṇārcanadīpikā of Jīva Gosvāmin", mode="prose", author="Jīva Gosvāmin",
         block_note_rx=r"^\[\*NOTE", drop_rx=r"^\(end page \d+\)$",
         ref_system="block p<n> (the e-text numbers only some verses and quotations; those numbers stay in the "
                    "text)", category="bhakti-shastra", tradition="gaudiya-vaishnava",
         notes="The contributor's English '[*NOTE: ...]' paragraphs are kept in extra.notes of the preceding "
               "passage; '(end page n)' lines are dropped."),
    Text(key="sa_jiva-gosvami-satsamdarbha", work="shat-sandarbha", title="Ṣaṭsaṃdarbha (Bhāgavatasaṃdarbha) of Jīva Gosvāmin",
         mode="prose", author="Jīva Gosvāmin", ref_system="block p<n> in reading order (the anucchedas are not "
         "marked reliably in the e-text)", category="bhakti-shastra", tradition="gaudiya-vaishnava",
         notes="Large file without reference markers; ingested block by block (refs p<n>). Quoted Bhāgavata "
               "verses keep their bracketed source references as given; 'BD:' paragraphs are as in the e-text."),
    # ------------------------------------------------------------------ Kāvya, Veda
    Text(key="sa_kAlidAsa-raghuvaMza", work="raghuvamsha", title="Raghuvaṃśa of Kālidāsa", prefixes=["Ragh"],
         padas=True, ref=canon, expect=AUTO, author="Kālidāsa", ref_system="sarga.verse",
         category="kavya", tradition="general"),
    Text(key="sa_sAmavedasaMhitA", work="samaveda-kauthuma", title="Sāmavedasaṃhitā (Kauthuma)", mode="linestart",
         linestart_rx=r"^(?P<num>\d+ \d+ \d+ \d{2} ?\d{2})(?P<pada>[a-z])\s+(?P<text>.*)$",
         linestart_end_rx=r"\.\.\s*\d+\s*$", ref=samaveda, expect=AUTO,
         ref_system="ārcika.prapāṭhaka.ardha.daśati.verse (the e-text's REFERENCE SYSTEM line; the running "
                    "verse number '.. n' is kept at the end of each verse as given)",
         category="veda-samhita", tradition="vedic",
         notes="Anshuman Pandey's input. A verse ends with the line carrying '.. <running number>'; its ref "
               "comes from that line's prefix (a few a-lines carry a mistyped prefix). In the uttarārcika the "
               "last two numbers are tṛca and verse. The ṛṣi/chandas/devatā lines are kept as heading/prose "
               "passages before the verses they introduce. Contributor terms (academic use only, no "
               "modification, written consent for any other use) => rights_class restricted."),
]

EXTRA_INGESTERS: list = []
