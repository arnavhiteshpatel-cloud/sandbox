// Human-readable names for library categories, languages, edition kinds, rights and catalog statuses.

export const LANGS = {
  sa: 'Sanskrit', en: 'English', hi: 'Hindi', gu: 'Gujarati', ta: 'Tamil', mr: 'Marathi', bn: 'Bengali',
  te: 'Telugu', kn: 'Kannada', ml: 'Malayalam', awa: 'Awadhi', pi: 'Pāli', pa: 'Punjabi', or: 'Odia', '?': 'Unknown',
};
export const langName = (code) => LANGS[code] || (code ? code.toUpperCase() : 'Unknown');

export const CATEGORY = {
  'gita': 'The Gītās',
  'itihasa': 'Itihāsa — the epics',
  'embedded-text': 'Texts within the epics',
  'upanishad': 'Upaniṣads',
  'veda-samhita': 'Vedic Saṃhitās',
  'brahmana': 'Brāhmaṇas',
  'aranyaka': 'Āraṇyakas',
  'vedic-ancillary': 'Vedic ancillary texts',
  'vedic-commentary': 'Vedic commentaries',
  'vedanga': 'Vedāṅga — grammar, metre, ritual science',
  'vedanga-commentary': 'Vedāṅga commentaries',
  'purana-maha': 'Mahāpurāṇas',
  'purana-upa': 'Upapurāṇas',
  'purana-sthala': 'Sthala-purāṇas — sacred places',
  'purana-maha-section': 'Sections of the Purāṇas',
  'smriti': 'Smṛti — law and conduct',
  'dharmasutra': 'Dharmasūtras',
  'dharma-digest': 'Dharma digests',
  'dharma-commentary': 'Dharma commentaries',
  'grihya-sutra': 'Gṛhyasūtras — household rites',
  'shrauta-sutra': 'Śrautasūtras — solemn rites',
  'darshana-sutra': 'Darśana sūtras — the schools of philosophy',
  'darshana-bhashya': 'Darśana commentaries (bhāṣya)',
  'darshana-subcommentary': 'Darśana sub-commentaries',
  'darshana-prakarana': 'Darśana manuals',
  'vedanta-prakarana': 'Vedānta manuals',
  'doxography': 'Surveys of the schools',
  'yoga-text': 'Yoga texts',
  'nath': 'Nātha tradition',
  'tantra-shaiva': 'Śaiva Tantras',
  'tantra-shakta': 'Śākta Tantras',
  'tantra-commentary': 'Tantra commentaries',
  'agama-shaiva': 'Śaiva Āgamas',
  'pancharatra-samhita': 'Pāñcarātra Saṃhitās',
  'vaishnava-ritual-manual': 'Vaiṣṇava ritual manuals',
  'sri-vidya': 'Śrīvidyā',
  'stotra': 'Stotras — hymns of praise',
  'devotional-poetry': 'Devotional poetry',
  'devotional-text': 'Devotional texts',
  'kavya': 'Kāvya — classical poetry',
  'katha': 'Kathā — story literature',
  'niti': 'Nīti — wisdom and statecraft',
  'subhashita': 'Subhāṣita — wise sayings',
  'arthashastra': 'Arthaśāstra — polity',
  'shastra-adjacent': 'Related śāstra',
  'uncategorized': 'Not yet categorised',
};

export function categoryName(c) {
  if (!c) return CATEGORY.uncategorized;
  return CATEGORY[c] || c.replace(/-/g, ' ').replace(/^\w/, (x) => x.toUpperCase());
}

/** Broad groups used to arrange the library's browse page, in reading order. */
export const GROUPS = [
  { id: 'gita-epics', title: 'Gītā & the Epics', blurb: 'The Bhagavad Gītā, the Mahābhārata and the Rāmāyaṇa.', cats: ['gita', 'itihasa', 'embedded-text'] },
  { id: 'upanishads', title: 'Upaniṣads', blurb: 'The philosophical heart of the Vedas.', cats: ['upanishad'] },
  { id: 'devotion', title: 'Devotion', blurb: 'Hymns, prayers and the poetry of bhakti.', cats: ['stotra', 'devotional-poetry', 'devotional-text'] },
  { id: 'puranas', title: 'Purāṇas', blurb: 'Stories of the gods, sages, kings and sacred places.', cats: ['purana-maha', 'purana-upa', 'purana-sthala', 'purana-maha-section'] },
  { id: 'philosophy', title: 'Philosophy & Yoga', blurb: 'The darśanas, their sūtras and commentaries, and the yoga texts.', cats: ['darshana-sutra', 'darshana-bhashya', 'darshana-subcommentary', 'darshana-prakarana', 'vedanta-prakarana', 'doxography', 'yoga-text', 'nath'] },
  { id: 'vedas', title: 'The Vedas', blurb: 'Saṃhitās, Brāhmaṇas, Āraṇyakas and their companions.', cats: ['veda-samhita', 'brahmana', 'aranyaka', 'vedic-ancillary', 'vedic-commentary'] },
  { id: 'tantra', title: 'Tantra & Āgama', blurb: 'Śaiva, Śākta and Vaiṣṇava ritual and contemplative traditions.', cats: ['tantra-shaiva', 'tantra-shakta', 'tantra-commentary', 'agama-shaiva', 'pancharatra-samhita', 'vaishnava-ritual-manual', 'sri-vidya'] },
  { id: 'dharma', title: 'Dharma & Ritual', blurb: 'Law, conduct, household and solemn rites, and the sciences of the Veda.', cats: ['smriti', 'dharmasutra', 'dharma-digest', 'dharma-commentary', 'grihya-sutra', 'shrauta-sutra', 'vedanga', 'vedanga-commentary'] },
  { id: 'literature', title: 'Literature & Wisdom', blurb: 'Poetry, stories, sayings and statecraft.', cats: ['kavya', 'katha', 'niti', 'subhashita', 'arthashastra', 'shastra-adjacent'] },
];

export function groupOf(cat) {
  const g = GROUPS.find((x) => x.cats.includes(cat));
  return g ? g.id : 'other';
}

/** Edition / source kinds. `short` is used on badges; `long` in source cards. */
export const KIND = {
  original: { short: 'Original', long: 'Original text', cls: 'original' },
  translation: { short: 'Translation', long: 'Scripture translation', cls: 'translation' },
  commentary: { short: 'Commentary', long: 'Commentary', cls: 'commentary' },
  'commentary-translation': { short: 'Commentary', long: 'Commentary (translated)', cls: 'commentary' },
  'word-meanings': { short: 'Word meanings', long: 'Word-by-word meanings', cls: 'translation' },
  summary: { short: 'Summary', long: 'Modern summary', cls: 'commentary' },
  note: { short: 'Ananta note', long: 'Ananta note', cls: 'note' },
};
export const kindInfo = (k) => KIND[k] || { short: k || 'Text', long: k || 'Text', cls: 'translation' };

/** Infers an edition kind from its id when an endpoint omits it (e.g. meaning-search results). */
export const RIGHTS = {
  redistributable: { label: 'Public domain / open licence', short: 'Open' },
  'personal-use': { label: 'For personal study (copyrighted or terms unclear)', short: 'Personal study' },
  restricted: { label: 'Restricted — imported by you; never exported', short: 'Restricted' },
};
export const rightsInfo = (r) => RIGHTS[r] || { label: r || 'Rights unknown', short: r || '—' };

export const STATUS = {
  'acquired-validated': { label: 'In library · checked', desc: 'In your library and complete: its structure (sections and verse counts) was checked against its source.' },
  'acquired-unvalidated': { label: 'In library · not yet checked', desc: 'In your library, but not yet checked line by line against its source.' },
  'partial': { label: 'Partly in library', desc: 'In your library, but only part of the text is available so far.' },
  'cataloged-not-acquired': { label: 'Catalogued, not yet in library', desc: 'Known and described, but no text of it is in your library yet.' },
  'restricted-only': { label: 'Restricted copies only', desc: 'Only copies with restrictive terms exist, so it is not included.' },
  'attested-unavailable': { label: 'Known, text unavailable', desc: 'Known from history or quotations, but the text is lost or survives only in fragments.' },
  'uncertain': { label: 'Survival uncertain', desc: 'Whether a text of this work survives is uncertain.' },
};
export const STATUS_ORDER = ['acquired-validated', 'acquired-unvalidated', 'partial', 'cataloged-not-acquired', 'restricted-only', 'attested-unavailable', 'uncertain'];

export const STAGES = {
  connecting: 'connecting…',
  listening: 'listening…',
  searching: 'searching the texts…',
  reflecting: 'reflecting…',
  writing: 'writing…',
  checking: 'checking citations…',
};

export const REGIONS = [
  { value: '', label: 'Not set — show several regions' },
  { value: 'IN', label: 'India' },
  { value: 'US', label: 'United States' },
  { value: 'UK', label: 'United Kingdom' },
  { value: 'CA', label: 'Canada' },
  { value: 'AU', label: 'Australia' },
];

export const TRADITIONS = [
  '', 'Advaita Vedānta', 'Viśiṣṭādvaita (Śrī Vaiṣṇava)', 'Dvaita (Mādhva)', 'Gauḍīya Vaiṣṇava', 'Puṣṭimārga (Vallabha)',
  'Swaminarayan', 'Vārkarī', 'Śaiva Siddhānta', 'Kashmir Śaivism', 'Vīraśaiva / Liṅgāyat', 'Śākta', 'Smārta',
  'Ārya Samāj', 'Sant / Bhakti poets', 'Exploring — no single tradition',
];

/** Display names for school ids used in Ananta's doctrinal map and concept notes. */
export const SCHOOLS = {
  'advaita': 'Advaita Vedānta', 'vishishtadvaita': 'Viśiṣṭādvaita (Rāmānuja)', 'dvaita': 'Dvaita (Madhva)',
  'gaudiya': 'Gauḍīya Vaiṣṇava', 'pushtimarg': 'Puṣṭimārga (Vallabha)', 'bhedabheda': 'Bhedābheda',
  'srivaishnava-tenkalai': 'Śrīvaiṣṇava — Teṅkalai', 'srivaishnava-vadakalai': 'Śrīvaiṣṇava — Vaḍakalai',
  'shaiva-siddhanta': 'Śaiva Siddhānta', 'pratyabhijna': 'Pratyabhijñā (Kashmir Śaivism)', 'virashaiva': 'Vīraśaiva / Liṅgāyat',
  'shakta': 'Śākta', 'yoga': 'Yoga (Patañjali)', 'hatha-yoga': 'Haṭha Yoga', 'samkhya': 'Sāṅkhya', 'nyaya': 'Nyāya',
  'mimamsa': 'Mīmāṃsā', 'vedic': 'Vedic', 'upanishadic': 'The Upaniṣads', 'puranic': 'The Purāṇas',
  'dharmashastra': 'Dharmaśāstra', 'general-epic': 'The epics themselves', 'tamil-ethical': 'Tamil ethical tradition',
  'sant': 'Sant poets', 'modern-reform': 'Modern reform movements', 'modern-critical': 'Modern critical readings',
  'scholarly-historical': 'Historical scholarship',
};
export const schoolName = (id) => SCHOOLS[id] || String(id || '').replace(/-/g, ' ').replace(/^\w/, (c) => c.toUpperCase());

// Languages a person can tell speech recognition to expect. '' = detect automatically. Automatic detection is
// unreliable between related languages — Gujarati in particular is usually heard as Hindi.
export const STT_LANGUAGES = [
  { value: '', label: 'Auto (detect)', short: 'Auto' },
  { value: 'en', label: 'English', short: 'English' },
  { value: 'hi', label: 'Hindi — हिन्दी', short: 'Hindi' },
  { value: 'gu', label: 'Gujarati — ગુજરાતી', short: 'Gujarati' },
  { value: 'mr', label: 'Marathi — मराठी', short: 'Marathi' },
  { value: 'ta', label: 'Tamil — தமிழ்', short: 'Tamil' },
  { value: 'te', label: 'Telugu — తెలుగు', short: 'Telugu' },
  { value: 'kn', label: 'Kannada — ಕನ್ನಡ', short: 'Kannada' },
  { value: 'bn', label: 'Bengali — বাংলা', short: 'Bengali' },
  { value: 'sa', label: 'Sanskrit — संस्कृतम्', short: 'Sanskrit' },
];
export const STT_LANGUAGE_HINT = 'Automatic detection often hears Gujarati as Hindi — if you speak Gujarati, choose Gujarati.';
