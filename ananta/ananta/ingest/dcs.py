"""Digital Corpus of Sanskrit (DCS), Oliver Hellwig — https://github.com/OliverHellwig/sanskrit

CoNLL-U dump: one folder per text, one file per DCS "chapter"; sentences carry
`sent_counter` (verse/paragraph number inside the chapter) and `sent_subcounter`.
Every token has lemma + morphology (+ unsandhied form for part of the corpus).

We group sentences that share a sent_counter into one passage (normally one verse), keep the
surface text exactly as DCS gives it (IAST), and store lemmas + unsandhied forms in `extra`
for lemma-aware Sanskrit search (which side-steps sandhi and compounding).

References: "<chapter numbers joined by '.'>.<sent_counter>". For the Mahābhārata this is
parvan.adhyāya.verse in the Pune critical-edition numbering that DCS follows; for the
Rāmāyaṇa kāṇḍa.sarga.verse (critical edition); for the Ṛgveda maṇḍala.sūkta.ṛc.
Where DCS chapter numbering differs from a traditional citation system (e.g. Kaṭha Upaniṣad
vallīs numbered 1–6 consecutively), `ref_system` says so, and `std_ref` maps are added
where known.

Not ingested (outside a Hindu scripture library, or purely technical): Buddhist and Jain
works, āyurveda/rasaśāstra, lexicons, poetics, secular/erotic kāvya. They are listed in
EXCLUDED with reasons so the decision is auditable.
"""
from __future__ import annotations

import os
import re
import subprocess
import unicodedata
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import raw_dir

REPO = "https://github.com/OliverHellwig/sanskrit.git"
SOURCE_ID = "dcs"

# DCS text name -> (work_id, english title, category, tradition, retrieval)
#   retrieval: "conversation" = eligible for guidance retrieval; "study" = library/search only
T = {
    # ---------------- Vedic saṃhitās
    "Ṛgveda": ("rigveda-shakala", "Ṛgveda Saṃhitā (Śākala)", "veda-samhita", "vedic", "conversation"),
    "Ṛgvedakhilāni": ("rigveda-khilani", "Ṛgveda Khilāni", "veda-samhita", "vedic", "study"),
    "Atharvaveda (Śaunaka)": ("atharvaveda-shaunaka", "Atharvaveda Saṃhitā (Śaunaka)", "veda-samhita", "vedic", "conversation"),
    "Atharvaveda (Paippalāda)": ("atharvaveda-paippalada", "Atharvaveda Saṃhitā (Paippalāda)", "veda-samhita", "vedic", "study"),
    "Taittirīyasaṃhitā": ("taittiriya-samhita", "Taittirīya Saṃhitā", "veda-samhita", "vedic", "study"),
    "Maitrāyaṇīsaṃhitā": ("maitrayani-samhita", "Maitrāyaṇī Saṃhitā", "veda-samhita", "vedic", "study"),
    "Kāṭhakasaṃhitā": ("kathaka-samhita", "Kāṭhaka Saṃhitā", "veda-samhita", "vedic", "study"),
    "Vājasaneyisaṃhitā (Mādhyandina)": ("vajasaneyi-samhita-madhyandina", "Vājasaneyi Saṃhitā (Mādhyandina)", "veda-samhita", "vedic", "conversation"),
    # ---------------- Brāhmaṇas, Āraṇyakas
    "Aitareyabrāhmaṇa": ("aitareya-brahmana", "Aitareya Brāhmaṇa", "brahmana", "vedic", "study"),
    "Kauṣītakibrāhmaṇa": ("kaushitaki-brahmana", "Kauṣītaki Brāhmaṇa", "brahmana", "vedic", "study"),
    "Śatapathabrāhmaṇa": ("shatapatha-brahmana", "Śatapatha Brāhmaṇa", "brahmana", "vedic", "conversation"),
    "Taittirīyabrāhmaṇa": ("taittiriya-brahmana", "Taittirīya Brāhmaṇa", "brahmana", "vedic", "study"),
    "Gopathabrāhmaṇa": ("gopatha-brahmana", "Gopatha Brāhmaṇa", "brahmana", "vedic", "study"),
    "Jaiminīyabrāhmaṇa": ("jaiminiya-brahmana", "Jaiminīya Brāhmaṇa", "brahmana", "vedic", "study"),
    "Jaiminīya-Upaniṣad-Brāhmaṇa": ("jaiminiya-upanishad-brahmana", "Jaiminīya Upaniṣad Brāhmaṇa", "brahmana", "vedic", "conversation"),
    "Pañcaviṃśabrāhmaṇa": ("panchavimsha-brahmana", "Pañcaviṃśa Brāhmaṇa", "brahmana", "vedic", "study"),
    "Ṣaḍviṃśabrāhmaṇa": ("shadvimsha-brahmana", "Ṣaḍviṃśa Brāhmaṇa", "brahmana", "vedic", "study"),
    "Sāmavidhānabrāhmaṇa": ("samavidhana-brahmana", "Sāmavidhāna Brāhmaṇa", "brahmana", "vedic", "study"),
    "Aitareya-Āraṇyaka": ("aitareya-aranyaka", "Aitareya Āraṇyaka", "aranyaka", "vedic", "study"),
    "Taittirīyāraṇyaka": ("taittiriya-aranyaka", "Taittirīya Āraṇyaka", "aranyaka", "vedic", "study"),
    "Śāṅkhāyanāraṇyaka": ("shankhayana-aranyaka", "Śāṅkhāyana Āraṇyaka", "aranyaka", "vedic", "study"),
    "Kaṭhāraṇyaka": ("katha-aranyaka", "Kaṭha Āraṇyaka", "aranyaka", "vedic", "study"),
    # ---------------- Upaniṣads
    "Bṛhadāraṇyakopaniṣad": ("brihadaranyaka-upanishad", "Bṛhadāraṇyaka Upaniṣad", "upanishad", "vedic", "conversation"),
    "Chāndogyopaniṣad": ("chandogya-upanishad", "Chāndogya Upaniṣad", "upanishad", "vedic", "conversation"),
    "Aitareyopaniṣad": ("aitareya-upanishad", "Aitareya Upaniṣad", "upanishad", "vedic", "conversation"),
    "Kaṭhopaniṣad": ("katha-upanishad", "Kaṭha Upaniṣad", "upanishad", "vedic", "conversation"),
    "Kauṣītakyupaniṣad": ("kaushitaki-upanishad", "Kauṣītaki Upaniṣad", "upanishad", "vedic", "conversation"),
    "Muṇḍakopaniṣad": ("mundaka-upanishad", "Muṇḍaka Upaniṣad", "upanishad", "vedic", "conversation"),
    "Taittirīyopaniṣad": ("taittiriya-upanishad", "Taittirīya Upaniṣad", "upanishad", "vedic", "conversation"),
    "Śvetāśvataropaniṣad": ("shvetashvatara-upanishad", "Śvetāśvatara Upaniṣad", "upanishad", "vedic", "conversation"),
    # DCS's file of this name holds the Amṛtanāda Upaniṣad ("śāstrāṇy adhītya medhāvī …"), not the Amṛtabindu
    # (= Brahmabindu, "mano hi dvividhaṃ proktaṃ …", ingested separately as brahmabindu-upanishad).
    "Amṛtabindūpaniṣat": ("amritanada-upanishad", "Amṛtanāda Upaniṣad (file titled Amṛtabindūpaniṣat in DCS)",
                          "upanishad", "yoga", "conversation"),
    "Brahmabindūpaniṣat": ("brahmabindu-upanishad", "Brahmabindu Upaniṣad", "upanishad", "vedanta", "conversation"),
    "Nādabindūpaniṣat": ("nadabindu-upanishad", "Nādabindu Upaniṣad", "upanishad", "yoga", "conversation"),
    "Garbhopaniṣat": ("garbha-upanishad", "Garbha Upaniṣad", "upanishad", "vedic", "study"),
    "Śira'upaniṣad": ("shira-upanishad-dcs", "Śira Upaniṣad (as named in DCS)", "upanishad", "shaiva", "conversation"),
    # ---------------- Vedāṅga / sūtras
    "Nirukta": ("nirukta", "Nirukta of Yāska", "vedanga", "vedic", "study"),
    "Aṣṭādhyāyī": ("ashtadhyayi", "Aṣṭādhyāyī of Pāṇini", "vedanga", "vedic", "study"),
    "Kāśikāvṛtti": ("kashika-vritti", "Kāśikāvṛtti", "vedanga-commentary", "vedic", "study"),
    "Ṛgvedavedāṅgajyotiṣa": ("vedanga-jyotisha-rk", "Vedāṅga Jyotiṣa (Ṛk recension)", "vedanga", "vedic", "study"),
    "Ṛgvidhāna": ("rigvidhana", "Ṛgvidhāna", "vedic-ancillary", "vedic", "study"),
    "Atharvaprāyaścittāni": ("atharva-prayashcittani", "Atharva-prāyaścittāni", "vedic-ancillary", "vedic", "study"),
    "Atharvavedapariśiṣṭa": ("atharvaveda-parishishta", "Atharvaveda Pariśiṣṭas", "vedic-ancillary", "vedic", "study"),
    "Kauśikasūtra": ("kaushika-sutra", "Kauśika Sūtra", "grihya-sutra", "vedic", "study"),
    "Kauśikasūtradārilabhāṣya": ("kaushika-sutra-darila-bhashya", "Dārila's Bhāṣya on the Kauśika Sūtra", "vedic-commentary", "vedic", "study"),
    "Kauśikasūtrakeśavapaddhati": ("kaushika-sutra-keshava-paddhati", "Keśava's Paddhati on the Kauśika Sūtra", "vedic-commentary", "vedic", "study"),
    "Vaitānasūtra": ("vaitana-sutra", "Vaitāna Sūtra", "shrauta-sutra", "vedic", "study"),
    **{n: (s, t, "grihya-sutra", "vedic", "study") for n, s, t in [
        ("Āpastambagṛhyasūtra", "apastamba-grihyasutra", "Āpastamba Gṛhyasūtra"),
        ("Āśvalāyanagṛhyasūtra", "ashvalayana-grihyasutra", "Āśvalāyana Gṛhyasūtra"),
        ("Baudhāyanagṛhyasūtra", "baudhayana-grihyasutra", "Baudhāyana Gṛhyasūtra"),
        ("Bhāradvājagṛhyasūtra", "bharadvaja-grihyasutra", "Bhāradvāja Gṛhyasūtra"),
        ("Gobhilagṛhyasūtra", "gobhila-grihyasutra", "Gobhila Gṛhyasūtra"),
        ("Hiraṇyakeśigṛhyasūtra", "hiranyakeshi-grihyasutra", "Hiraṇyakeśi Gṛhyasūtra"),
        ("Jaiminigṛhyasūtra", "jaimini-grihyasutra", "Jaimini Gṛhyasūtra"),
        ("Kauṣītakagṛhyasūtra", "kaushitaka-grihyasutra", "Kauṣītaka Gṛhyasūtra"),
        ("Khādiragṛhyasūtra", "khadira-grihyasutra", "Khādira Gṛhyasūtra"),
        ("Kāṭhakagṛhyasūtra", "kathaka-grihyasutra", "Kāṭhaka Gṛhyasūtra"),
        ("Mānavagṛhyasūtra", "manava-grihyasutra", "Mānava Gṛhyasūtra"),
        ("Pāraskaragṛhyasūtra", "paraskara-grihyasutra", "Pāraskara Gṛhyasūtra"),
        ("Śāṅkhāyanagṛhyasūtra", "shankhayana-grihyasutra", "Śāṅkhāyana Gṛhyasūtra"),
        ("Vaikhānasagṛhyasūtra", "vaikhanasa-grihyasutra", "Vaikhānasa Gṛhyasūtra"),
        ("Vārāhagṛhyasūtra", "varaha-grihyasutra", "Vārāha Gṛhyasūtra"),
    ]},
    **{n: (s, t, "shrauta-sutra", "vedic", "study") for n, s, t in [
        ("Āpastambaśrautasūtra", "apastamba-shrautasutra", "Āpastamba Śrautasūtra"),
        ("Āśvālāyanaśrautasūtra", "ashvalayana-shrautasutra", "Āśvalāyana Śrautasūtra"),
        ("Baudhāyanaśrautasūtra", "baudhayana-shrautasutra", "Baudhāyana Śrautasūtra"),
        ("Bhāradvājaśrautasūtra", "bharadvaja-shrautasutra", "Bhāradvāja Śrautasūtra"),
        ("Drāhyāyaṇaśrautasūtra", "drahyayana-shrautasutra", "Drāhyāyaṇa Śrautasūtra"),
        ("Hiraṇyakeśiśrautasūtra", "hiranyakeshi-shrautasutra", "Hiraṇyakeśi Śrautasūtra"),
        ("Jaiminīyaśrautasūtra", "jaiminiya-shrautasutra", "Jaiminīya Śrautasūtra"),
        ("Kātyāyanaśrautasūtra", "katyayana-shrautasutra", "Kātyāyana Śrautasūtra"),
        ("Lāṭyāyanaśrautasūtra", "latyayana-shrautasutra", "Lāṭyāyana Śrautasūtra"),
        ("Mānavaśrautasūtra", "manava-shrautasutra", "Mānava Śrautasūtra"),
        ("Śāṅkhāyanaśrautasūtra", "shankhayana-shrautasutra", "Śāṅkhāyana Śrautasūtra"),
        ("Vaikhānasaśrautasūtra", "vaikhanasa-shrautasutra", "Vaikhānasa Śrautasūtra"),
        ("Vārāhaśrautasūtra", "varaha-shrautasutra", "Vārāha Śrautasūtra"),
    ]},
    # ---------------- Dharma
    "Āpastambadharmasūtra": ("apastamba-dharmasutra", "Āpastamba Dharmasūtra", "dharmasutra", "smarta", "conversation"),
    "Baudhāyanadharmasūtra": ("baudhayana-dharmasutra", "Baudhāyana Dharmasūtra", "dharmasutra", "smarta", "conversation"),
    "Gautamadharmasūtra": ("gautama-dharmasutra", "Gautama Dharmasūtra", "dharmasutra", "smarta", "conversation"),
    "Vasiṣṭhadharmasūtra": ("vasishtha-dharmasutra", "Vasiṣṭha Dharmasūtra", "dharmasutra", "smarta", "conversation"),
    "Vaikhānasadharmasūtra": ("vaikhanasa-dharmasutra", "Vaikhānasa Dharmasūtra", "dharmasutra", "vaikhanasa", "study"),
    "Manusmṛti": ("manusmriti", "Manusmṛti (Mānava Dharmaśāstra)", "smriti", "smarta", "conversation"),
    "Yājñavalkyasmṛti": ("yajnavalkya-smriti", "Yājñavalkya Smṛti", "smriti", "smarta", "conversation"),
    "Nāradasmṛti": ("narada-smriti", "Nārada Smṛti", "smriti", "smarta", "conversation"),
    "Viṣṇusmṛti": ("vishnu-smriti", "Viṣṇu Smṛti", "smriti", "smarta", "conversation"),
    "Kātyāyanasmṛti": ("katyayana-smriti", "Kātyāyana Smṛti", "smriti", "smarta", "study"),
    "Parāśaradharmasaṃhitā": ("parashara-smriti", "Parāśara Smṛti (Dharmasaṃhitā)", "smriti", "smarta", "conversation"),
    "Parāśarasmṛtiṭīkā": ("parashara-smriti-madhaviya", "Mādhava's commentary on the Parāśara Smṛti", "dharma-commentary", "smarta", "study"),
    "Vṛddhayamasmṛti": ("vriddha-yama-smriti", "Vṛddha-Yama Smṛti", "smriti", "smarta", "study"),
    "Gṛhastharatnākara": ("grihastha-ratnakara", "Gṛhastharatnākara of Caṇḍeśvara", "dharma-digest", "smarta", "study"),
    # ---------------- Itihāsa
    "Mahābhārata": ("mahabharata", "Mahābhārata", "itihasa", "general", "conversation"),
    "Harivaṃśa": ("harivamsha", "Harivaṃśa", "itihasa", "vaishnava", "conversation"),
    "Rāmāyaṇa": ("ramayana-valmiki", "Rāmāyaṇa of Vālmīki", "itihasa", "vaishnava", "conversation"),
    "Bhāratamañjarī": ("bharata-manjari", "Bhāratamañjarī of Kṣemendra", "kavya", "general", "study"),
    # ---------------- Purāṇas
    "Agnipurāṇa": ("agni-purana", "Agni Purāṇa", "purana-maha", "general", "conversation"),
    "Bhāgavatapurāṇa": ("bhagavata-purana", "Bhāgavata Purāṇa", "purana-maha", "vaishnava", "conversation"),
    "Garuḍapurāṇa": ("garuda-purana", "Garuḍa Purāṇa", "purana-maha", "vaishnava", "conversation"),
    "Kūrmapurāṇa": ("kurma-purana", "Kūrma Purāṇa", "purana-maha", "general", "conversation"),
    "Liṅgapurāṇa": ("linga-purana", "Liṅga Purāṇa", "purana-maha", "shaiva", "conversation"),
    "Matsyapurāṇa": ("matsya-purana", "Matsya Purāṇa", "purana-maha", "general", "conversation"),
    "Skandapurāṇa": ("skanda-purana", "Skanda Purāṇa", "purana-maha", "shaiva", "conversation"),
    "Skandapurāṇa (Revākhaṇḍa)": ("skanda-purana-reva-khanda", "Skanda Purāṇa — Revākhaṇḍa", "purana-maha-section", "shaiva", "conversation"),
    "Śivapurāṇa": ("shiva-purana", "Śiva Purāṇa", "purana-maha", "shaiva", "conversation"),
    "Varāhapurāṇa": ("varaha-purana", "Varāha Purāṇa", "purana-maha", "vaishnava", "conversation"),
    "Viṣṇupurāṇa": ("vishnu-purana", "Viṣṇu Purāṇa", "purana-maha", "vaishnava", "conversation"),
    "Kālikāpurāṇa": ("kalika-purana", "Kālikā Purāṇa", "purana-upa", "shakta", "conversation"),
    "Narasiṃhapurāṇa": ("narasimha-purana", "Narasiṃha Purāṇa", "purana-upa", "vaishnava", "conversation"),
    "Devīmāhātmya": ("devi-mahatmya", "Devī Māhātmya (Mārkaṇḍeya Purāṇa 81–93)", "embedded-text", "shakta", "conversation"),
    "Gokarṇapurāṇasāraḥ": ("gokarna-purana-sara", "Gokarṇapurāṇasāra", "purana-sthala", "shaiva", "study"),
    # ---------------- Darśanas
    "Nyāyasūtra": ("nyaya-sutra", "Nyāya Sūtra of Gautama", "darshana-sutra", "nyaya", "conversation"),
    "Nyāyabhāṣya": ("nyaya-sutra-vatsyayana-bhashya", "Nyāya Bhāṣya of Vātsyāyana", "darshana-bhashya", "nyaya", "study"),
    "Tarkasaṃgraha": ("tarka-sangraha", "Tarkasaṃgraha of Annaṃbhaṭṭa", "darshana-prakarana", "nyaya", "study"),
    "Vaiśeṣikasūtra": ("vaisheshika-sutra", "Vaiśeṣika Sūtra of Kaṇāda", "darshana-sutra", "vaisheshika", "conversation"),
    "Vaiśeṣikasūtravṛtti": ("vaisheshika-sutra-vritti", "Vṛtti on the Vaiśeṣika Sūtra", "darshana-bhashya", "vaisheshika", "study"),
    "Sāṃkhyakārikā": ("samkhya-karika", "Sāṃkhyakārikā of Īśvarakṛṣṇa", "darshana-sutra", "samkhya", "conversation"),
    "Sāṃkhyakārikābhāṣya": ("samkhya-karika-gaudapada-bhashya", "Gauḍapāda's Bhāṣya on the Sāṃkhyakārikā", "darshana-bhashya", "samkhya", "study"),
    "Sāṃkhyatattvakaumudī": ("samkhya-tattva-kaumudi", "Sāṃkhyatattvakaumudī of Vācaspati Miśra", "darshana-subcommentary", "samkhya", "study"),
    "Yogasūtra": ("yoga-sutra", "Yoga Sūtra of Patañjali", "darshana-sutra", "yoga", "conversation"),
    "Yogasūtrabhāṣya": ("yoga-sutra-vyasa-bhashya", "Vyāsa's Bhāṣya on the Yoga Sūtra", "darshana-bhashya", "yoga", "conversation"),
    "Tattvavaiśāradī": ("yoga-sutra-tattvavaisharadi", "Tattvavaiśāradī of Vācaspati Miśra", "darshana-subcommentary", "yoga", "study"),
    "Rājamārtaṇḍa": ("yoga-sutra-rajamartanda", "Rājamārtaṇḍa of Bhoja", "darshana-bhashya", "yoga", "study"),
    "Mīmāṃsāsūtrabhāṣya": ("mimamsa-sutra-shabara-bhashya", "Śābara Bhāṣya on the Mīmāṃsā Sūtra", "darshana-bhashya", "purva-mimamsa", "study"),
    "Sarvadarśanasaṃgraha": ("sarvadarshana-sangraha", "Sarvadarśanasaṃgraha of Mādhava", "doxography", "advaita", "study"),
    "Saṃvitsiddhi": ("samvit-siddhi", "Saṃvitsiddhi of Yāmuna", "vedanta-prakarana", "vishishtadvaita", "study"),
    "Aṣṭāvakragīta": ("ashtavakra-gita", "Aṣṭāvakra Gītā", "gita", "advaita", "conversation"),
    "Janmamaraṇavicāra": ("janmamarana-vicara", "Janmamaraṇavicāra", "tantra-shaiva", "kashmir-shaiva", "conversation"),
    # ---------------- Āgama / Tantra / Śaiva / Śākta / Pāñcarātra / Nātha
    "Devīkālottarāgama": ("devikalottara-agama", "Devīkālottara Āgama", "agama-shaiva", "shaiva", "conversation"),
    "Mṛgendratantra": ("mrigendra-tantra", "Mṛgendra Tantra (Āgama)", "agama-shaiva", "shaiva-siddhanta", "study"),
    "Mṛgendraṭīkā": ("mrigendra-tantra-vritti", "Nārāyaṇakaṇṭha's commentary on the Mṛgendra Tantra", "tantra-commentary", "shaiva-siddhanta", "study"),
    "Śivasūtra": ("shiva-sutra", "Śiva Sūtra of Vasugupta", "tantra-shaiva", "kashmir-shaiva", "conversation"),
    "Śivasūtravārtika": ("shiva-sutra-vartika", "Vārtika on the Śiva Sūtra", "tantra-commentary", "kashmir-shaiva", "study"),
    "Spandakārikā": ("spanda-karika", "Spandakārikā", "tantra-shaiva", "kashmir-shaiva", "conversation"),
    "Spandakārikānirṇaya": ("spanda-karika-nirnaya", "Spandanirṇaya of Kṣemarāja", "tantra-commentary", "kashmir-shaiva", "study"),
    "Tantrāloka": ("tantraloka", "Tantrāloka of Abhinavagupta", "tantra-shaiva", "kashmir-shaiva", "study"),
    "Tantrasāra": ("tantrasara", "Tantrasāra of Abhinavagupta", "tantra-shaiva", "kashmir-shaiva", "study"),
    "Bhairavastava": ("bhairava-stava", "Bhairavastava of Abhinavagupta", "stotra", "kashmir-shaiva", "conversation"),
    "Vātūlanāthasūtras": ("vatulanatha-sutra", "Vātūlanātha Sūtras", "tantra-shaiva", "kashmir-shaiva", "study"),
    "Vātūlanāthasūtravṛtti": ("vatulanatha-sutra-vritti", "Vṛtti on the Vātūlanātha Sūtras", "tantra-commentary", "kashmir-shaiva", "study"),
    "Pāśupatasūtra": ("pashupata-sutra", "Pāśupata Sūtra", "tantra-shaiva", "pashupata", "study"),
    "Pañcārthabhāṣya": ("pashupata-sutra-kaundinya-bhashya", "Kauṇḍinya's Pañcārthabhāṣya", "tantra-commentary", "pashupata", "study"),
    "Gaṇakārikā": ("ganakarika", "Gaṇakārikā", "tantra-shaiva", "pashupata", "study"),
    "Mahācīnatantra": ("mahacina-tantra", "Mahācīna Tantra", "tantra-shakta", "shakta", "study"),
    "Mātṛkābhedatantra": ("matrikabheda-tantra", "Mātṛkābheda Tantra", "tantra-shakta", "shakta", "study"),
    "Toḍalatantra": ("todala-tantra", "Toḍala Tantra", "tantra-shakta", "shakta", "study"),
    "Uḍḍāmareśvaratantra": ("uddamareshvara-tantra", "Uḍḍāmareśvara Tantra", "tantra-shaiva", "shaiva", "study"),
    "Paraśurāmakalpasūtra": ("parashurama-kalpasutra", "Paraśurāma Kalpasūtra", "sri-vidya", "shakta", "study"),
    "Śāktavijñāna": ("shakta-vijnana", "Śāktavijñāna", "tantra-shakta", "shakta", "study"),
    "Sātvatatantra": ("satvata-tantra", "Sātvata Tantra", "pancharatra-samhita", "vaishnava", "conversation"),
    "Amaraughaśāsana": ("amaraugha-shasana", "Amaraughaśāsana", "nath", "nath", "study"),
    "Commentary on Amaraughaśāsana": ("amaraugha-shasana-commentary", "Commentary on the Amaraughaśāsana", "nath", "nath", "study"),
    "Gorakṣaśataka": ("goraksha-shataka", "Gorakṣaśataka", "yoga-text", "nath", "study"),
    "Haṭhayogapradīpikā": ("hatha-yoga-pradipika", "Haṭhayogapradīpikā of Svātmārāma", "yoga-text", "nath", "study"),
    "Gheraṇḍasaṃhitā": ("gheranda-samhita", "Gheraṇḍa Saṃhitā", "yoga-text", "hatha", "study"),
    # ---------------- Bhakti and devotional
    "Haribhaktivilāsa": ("hari-bhakti-vilasa", "Haribhaktivilāsa", "vaishnava-ritual-manual", "gaudiya", "study"),
    "Gītagovinda": ("gita-govinda", "Gītagovinda of Jayadeva", "devotional-poetry", "vaishnava", "conversation"),
    "Mukundamālā": ("mukunda-mala", "Mukundamālā of Kulaśekhara", "stotra", "sri-vaishnava", "conversation"),
    "Haṃsadūta": ("hamsaduta-rupa", "Haṃsadūta of Rūpa Gosvāmin", "devotional-poetry", "gaudiya", "study"),
    "Haṃsasaṃdeśa": ("hamsa-sandesha", "Haṃsasaṃdeśa of Vedānta Deśika", "devotional-poetry", "sri-vaishnava", "study"),
    "Kṛṣṇāmṛtamahārṇava": ("krishnamrita-maharnava", "Kṛṣṇāmṛtamahārṇava of Madhva", "devotional-text", "dvaita", "conversation"),
    "Sūryaśataka": ("surya-shataka", "Sūryaśataka of Mayūra", "stotra", "saura", "study"),
    "Bhramarāṣṭaka": ("bhramarashtaka", "Bhramarāṣṭaka", "stotra", "general", "study"),
    # ---------------- Niti, kathā, kāvya with religious/ethical content
    "Arthaśāstra": ("arthashastra", "Arthaśāstra of Kauṭilya", "arthashastra", "general", "conversation"),
    "Hitopadeśa": ("hitopadesha", "Hitopadeśa of Nārāyaṇa", "niti", "general", "conversation"),
    "Tantrākhyāyikā": ("panchatantra-tantrakhyayika", "Tantrākhyāyikā (Pañcatantra, Kashmiri recension)", "niti", "general", "conversation"),
    "Śatakatraya": ("bhartrihari-shatakatraya", "Śatakatraya of Bhartṛhari", "subhashita", "general", "conversation"),
    "Kathāsaritsāgara": ("kathasaritsagara", "Kathāsaritsāgara of Somadeva", "katha", "general", "study"),
    "Vetālapañcaviṃśatikā": ("vetala-panchavimshati", "Vetālapañcaviṃśatikā", "katha", "general", "study"),
    "Śukasaptati": ("shukasaptati", "Śukasaptati", "katha", "general", "study"),
    "Bṛhatkathāślokasaṃgraha": ("brihatkatha-shlokasangraha", "Bṛhatkathāślokasaṃgraha of Budhasvāmin", "katha", "general", "study"),
    "Kumārasaṃbhava": ("kumarasambhava", "Kumārasaṃbhava of Kālidāsa", "kavya", "shaiva", "study"),
    "Kirātārjunīya": ("kiratarjuniya", "Kirātārjunīya of Bhāravi", "kavya", "general", "study"),
    "Nāṭyaśāstra": ("natyashastra", "Nāṭyaśāstra of Bharata", "shastra-adjacent", "general", "study"),
}

EXCLUDED = {
    "Buddhist works (not Hindu scripture)": ["Abhidharmakośa", "Abhidharmakośabhāṣya", "Acintyastava", "Aṣṭasāhasrikā",
        "Avadānaśataka", "Bodhicaryāvatāra", "Buddhacarita", "Divyāvadāna", "Lalitavistara", "Laṅkāvatārasūtra",
        "Mūlamadhyamakārikāḥ", "Nyāyabindu", "Prasannapadā", "Saddharmapuṇḍarīkasūtra", "Saundarānanda",
        "Saṅghabhedavastu", "Śikṣāsamuccaya", "Viṃśatikākārikā", "Viṃśatikāvṛtti", "Sphuṭārthāvyākhyā"],
    "Jain works": ["Bhadrabāhucarita"],
    "Āyurveda / rasaśāstra / technical": ["Agastīyaratnaparīkṣā", "Ayurvedarasāyana", "Aṣṭāṅgahṛdayasaṃhitā",
        "Aṣṭāṅganighaṇṭu", "Aṣṭāṅgasaṃgraha", "Bhāvaprakāśa", "Bījanighaṇṭu", "Carakasaṃhitā", "Carakatattvapradīpikā",
        "Dhanvantarinighaṇṭu", "Indu (ad AHS)", "Kaiyadevanighaṇṭu", "Madanapālanighaṇṭu", "Nibandhasaṃgraha",
        "Nāḍīparīkṣā", "Rasahṛdayatantra", "Rasakāmadhenu", "Rasamañjarī", "Rasaprakāśasudhākara", "Rasaratnasamuccaya",
        "Rasaratnasamuccayabodhinī", "Rasaratnasamuccayadīpikā", "Rasaratnasamuccayaṭīkā", "Rasaratnākara",
        "Rasasaṃketakalikā", "Rasataraṅgiṇī", "Rasendracintāmaṇi", "Rasendracūḍāmaṇi", "Rasendrasārasaṃgraha",
        "Rasādhyāya", "Rasādhyāyaṭīkā", "Rasārṇava", "Rasārṇavakalpa", "Rājanighaṇṭu", "Suśrutasaṃhitā",
        "Sarvāṅgasundarā", "Yogaratnākara", "Ānandakanda", "Āyurvedadīpikā", "Śārṅgadharasaṃhitā",
        "Śārṅgadharasaṃhitādīpikā", "Kṛṣiparāśara", "Dhanurveda", "Śyainikaśāstra", "Sūryasiddhānta",
        "Maṇimāhātmya", "Ṭikanikayātrā", "Ratnadīpikā", "Ratnaṭīkā", "Mugdhāvabodhinī", "Padārthacandrikā",
        "Paramānandīyanāmamālā", "Nighaṇṭuśeṣa"],
    "Lexicons and poetics": ["Amarakośa", "Abhidhānacintāmaṇi", "Trikāṇḍaśeṣa", "Kāvyādarśa", "Kāvyālaṃkāra",
        "Kāvyālaṃkāravṛtti", "Commentary on the Kāvyālaṃkāravṛtti", "Kādambarīsvīkaraṇasūtramañjarī",
        "Commentary on the Kādambarīsvīkaraṇasūtramañjarī", "Abhinavacintāmaṇi", "Nāṭyaśāstravivṛti"],
    "Secular / erotic kāvya and manuals": ["Amaruśataka", "Caurapañcaśikā", "Daśakumāracarita", "Harṣacarita",
        "Kokilasaṃdeśa", "Meghadūta", "Narmamālā", "Rasikapriyā", "Rasikasaṃjīvanī", "Smaradīpikā", "Ṛtusaṃhāra",
        "Āryāsaptaśatī", "Kāmasūtra", "Sūryaśatakaṭīkā", "Bhallaṭaśataka"],
    "Duplicate of a fuller edition already ingested (Gita commentaries via Gita Supersite)": ["Gūḍhārthadīpikā"],
}

# Known differences between DCS chapter numbering and conventional citation
REF_NOTES = {
    "katha-upanishad": "DCS numbers the six vallīs 1–6; conventional citation is adhyāya.vallī.mantra (1.1–1.3, 2.1–2.3).",
}


def std_ref(work_id: str, ref: str) -> str | None:
    """Map a DCS ref to the conventional citation where the systems differ."""
    if work_id == "katha-upanishad":
        m = re.fullmatch(r"(\d+)\.(\d+)", ref)
        if m:
            v = int(m.group(1))
            return f"{1 if v <= 3 else 2}.{(v - 1) % 3 + 1}.{m.group(2)}"
    return None


def ensure_repo() -> Path:
    d = raw_dir() / "dcs"
    files = d / "dcs" / "data" / "conllu" / "files"
    if not files.exists():
        d.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", REPO, str(d)], check=True)
        subprocess.run(["git", "-C", str(d), "sparse-checkout", "set", "dcs/data/conllu"], check=True)
    return files


_CH = re.compile(r"^(.*?)-(\d{4})-(.*)-(\d+)\.conllu$")


def _chapter_ref(citation: str) -> tuple[str, str]:
    """'MBh, 1, 1' -> ('1.1', 'MBh, 1, 1'); 'KaṭhUp, 2' -> ('2', ...); 'AHS, Sū., 8' -> ('su.8', ...)"""
    parts = [p.strip() for p in citation.split(",")]
    if len(parts) > 1:
        parts = parts[1:]
    out = []
    for p in parts:
        if re.fullmatch(r"\d+", p):
            out.append(str(int(p)))
        else:
            s = unicodedata.normalize("NFD", p.lower())
            s = "".join(c for c in s if unicodedata.category(c) != "Mn")
            s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
            if s:
                out.append(s)
    return ".".join(out) or "0", citation


def _parse_conllu(path: Path):
    """Yield (sent_counter, sent_subcounter, text, lemmas, unsandhied) per sentence."""
    cur = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("# text = "):
                if cur:
                    yield cur
                cur = {"text": line[9:].strip(), "c": None, "s": None, "lem": [], "uns": []}
            elif line.startswith("# sent_counter = ") and cur is not None:
                cur["c"] = line.split("=", 1)[1].strip()
            elif line.startswith("# sent_subcounter = ") and cur is not None:
                cur["s"] = line.split("=", 1)[1].strip()
            elif line and line[0].isdigit() and cur is not None:
                cols = line.split("\t")
                if "-" in cols[0] or len(cols) < 10:
                    continue
                if cols[2] and cols[2] != "_":
                    cur["lem"].append(cols[2])
                m = re.search(r"Unsandhied=([^|]+)", cols[9])
                if m:
                    cur["uns"].append(m.group(1))
    if cur:
        yield cur


def ingest_text(files: Path, dirname: str, nfc_name: str) -> str | None:
    work_id, title, category, tradition, retrieval = T[nfc_name]
    chapters = []
    for fn in os.listdir(files / dirname):
        if not fn.endswith(".conllu"):
            continue
        m = _CH.match(unicodedata.normalize("NFC", fn))
        if not m:
            continue
        chapters.append((int(m.group(2)), m.group(3), fn))
    chapters.sort()
    e = Edition(
        edition_id=f"{work_id}.sa.dcs", work_id=work_id, title=f"{title} — Sanskrit (DCS)", lang="sa",
        kind="original", script="Latn", source_id=SOURCE_ID, source_url="https://github.com/OliverHellwig/sanskrit",
        license="Digital Corpus of Sanskrit data (Oliver Hellwig). Reported as CC BY 4.0 — verification pending; treated as personal-use until confirmed.",
        rights_class="personal-use",
        attribution="Oliver Hellwig, Digital Corpus of Sanskrit (DCS), 2010–2024",
        ref_system="DCS chapter citation + sentence counter (" + REF_NOTES.get(work_id, "follows the DCS base edition") + ")",
        completeness="unknown", ingester="ananta.ingest.dcs",
        notes=f"category={category}; tradition={tradition}; retrieval={retrieval}; chapters={len(chapters)}",
    )
    with EditionWriter(e) as w:
        for _, citation, fn in chapters:
            cref, clabel = _chapter_ref(citation)
            groups: dict[str, dict] = {}
            order: list[str] = []
            for s in _parse_conllu(files / dirname / fn):
                key = s["c"] or str(len(order) + 1)
                if key not in groups:
                    groups[key] = {"text": [], "lem": [], "uns": []}
                    order.append(key)
                g = groups[key]
                g["text"].append(s["text"])
                g["lem"].extend(s["lem"])
                g["uns"].extend(s["uns"])
            for key in order:
                g = groups[key]
                lem = " ".join(dict.fromkeys(g["lem"]))
                extra = {"lemmas": lem}
                sr = std_ref(work_id, f"{cref}.{key}")
                if sr:
                    extra["alt_refs"] = {"conventional": sr}
                if g["uns"]:
                    extra["unsandhied"] = " ".join(g["uns"])
                w.add(Passage(ref=f"{cref}.{key}", text="\n".join(g["text"]), path=[title, clabel],
                              ref_label=f"{title} {cref}.{key}", kind="verse", lang="sa", translit=None,
                              extra=extra))
    return e.edition_id


def run(only: list[str] | None = None) -> list[str]:
    files = ensure_repo()
    made = []
    for dirname in sorted(os.listdir(files)):
        nfc_name = unicodedata.normalize("NFC", dirname)
        if nfc_name not in T:
            continue
        if only and T[nfc_name][0] not in only:
            continue
        try:
            eid = ingest_text(files, dirname, nfc_name)
            if eid:
                made.append(eid)
                print("ok", eid, flush=True)
        except Exception as ex:  # keep going; report
            print("FAILED", nfc_name, ex, flush=True)
    return made


def unclassified() -> list[str]:
    files = ensure_repo()
    known = set(T) | {n for v in EXCLUDED.values() for n in v}
    return sorted(unicodedata.normalize("NFC", d) for d in os.listdir(files)
                  if unicodedata.normalize("NFC", d) not in known and d != "lookup")


if __name__ == "__main__":
    import sys
    print("unclassified:", unclassified())
    run(sys.argv[1:] or None)
