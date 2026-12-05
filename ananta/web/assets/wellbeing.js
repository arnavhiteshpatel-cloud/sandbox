// Pure logic for a calm, unhurried conversation (no DOM; unit-tested in Node by tests/test_ui.py):
// gentle starting points, what the person wants from a turn, the one practice a reply suggests, and a quiet note
// after very long or late sessions. Nothing here counts streaks, nags, or speaks for a deity.

/** Starting points on the home screen: human situations, not topics or quizzes. They only place words in the
 *  composer for the person to continue; they never send anything and never dispense a verse. */
export const STARTERS = [
  { id: 'betrayed', label: 'Someone I trusted hurt me', text: 'Someone I trusted has hurt me, and I keep going over it. ' },
  { id: 'forgive', label: 'I can’t forgive myself', text: 'There is something I did that I can’t forgive myself for. ' },
  { id: 'duty', label: 'I don’t know what my duty is', text: 'I am torn about what I should do, and I don’t know what my duty is here. ' },
  { id: 'loss', label: 'I’ve lost someone', text: 'I have lost someone, and ' },
  { id: 'heavy', label: 'Everything feels heavy', text: 'Everything feels heavy lately, and I am not sure why. ' },
  { id: 'verse', label: 'A verse I keep thinking about', text: 'There is a verse I keep coming back to: ' },
];

/** What would help right now — optional, one per turn; the default is to let Ananta judge. Ids match the server's
 *  ananta/server/understanding.py STANCES. */
export const STANCES = [
  { id: 'listen', label: 'Just listen', hint: 'Reflect back what you hear; no advice yet.' },
  { id: 'think', label: 'Help me think', hint: 'Help me think it through.' },
  { id: 'scripture', label: 'What scripture says', hint: 'What do the texts say about this?' },
  { id: 'practical', label: 'Something practical', hint: 'Something I could actually do.' },
];

const MARKERS = /\s*\[(?:N|C|D)?\d{1,2}\]/g;
// Sentences that offer one concrete thing to do. Anchored at the start of a sentence so a mention in passing
// ("practice is hard") does not count; questions are never taken.
const PRACTICE_START = new RegExp('^(?:' + [
  '(?:one|a)\\s+(?:small|simple|concrete|gentle|practical|possible)?\\s*(?:practice|step|thing you (?:could|might) (?:try|do)|way to (?:practi[cs]e|begin|start)|exercise)\\b',
  'try (?:this|writing|sitting|taking|setting|saying|naming|spending|making|keeping|noticing|reading|going|calling|asking|offering)\\b',
  '(?:this week|today|tonight|tomorrow|each (?:morning|evening|night|day)|every (?:morning|evening|night|day)|before you (?:sleep|begin|start)|for the next (?:few|seven|three|\\w+) days)\\b[^.?!]{0,60}?\\b(?:try|write|sit|take|set|name|spend|make|keep|notice|read|go|call|ask|offer|say|light|walk|pause|breathe)\\b',
  'you (?:could|might) (?:try|begin|start)\\b',
  'a practice for (?:today|this week|now)\\b',
].join('|') + ')', 'i');

function sentences(text) {
  return String(text || '').replace(/\r\n/g, '\n').split(/\n{2,}|(?<=[.!?])\s+(?=[A-Z“"‘'])/).map((s) => s.trim()).filter(Boolean);
}

/**
 * The one concrete practice a reply suggests, as written there (citation markers removed), or null.
 * Only surfaces what the reply already says; never writes a practice. Skipped for crisis replies.
 */
export function findPractice(text, { crisis = false } = {}) {
  if (crisis) return null;
  for (const raw of sentences(text)) {
    const s = raw.replace(MARKERS, '').replace(/^[-*•]\s+/, '').trim();
    if (s.endsWith('?')) continue;
    if (s.split(/\s+/).length < 5 || s.length > 420) continue;
    if (PRACTICE_START.test(s)) return s;
  }
  return null;
}

/**
 * A quiet note after a very long session, or a long one late at night, pointing back to rest and to people.
 * session: {startedAt, now (ms), turns, hour (0–23, local)}. Returns the note's text or null. Never guilt, never a
 * count of days, never a reason to come back.
 */
export function restNote({ startedAt, now, turns = 0, hour }) {
  const minutes = (now - startedAt) / 60000;
  const late = hour >= 0 && hour < 5;
  if (late && minutes >= 30) {
    return 'It is late, and we have been talking for a while. Rest can help more than another answer tonight. ' +
      'If this is weighing on you, consider telling someone you trust tomorrow — a friend, a family member, a teacher or a counsellor. ' +
      'This conversation will still be here.';
  }
  if (minutes >= 90 || turns >= 25) {
    return 'We have been talking for a long time. It may help to pause, take a walk or have some water, ' +
      'and to bring what matters most here to someone you trust — they can be with you in ways I cannot. ' +
      'This conversation will still be here when you return.';
  }
  return null;
}

/** Session bookkeeping for restNote (this tab only; never sent anywhere). A gap of 30 minutes starts a new session. */
export function nextSession(prev, now) {
  if (!prev || !prev.startedAt || now - (prev.lastAt || 0) > 30 * 60000) return { startedAt: now, lastAt: now, turns: 1, noted: false };
  return { ...prev, lastAt: now, turns: (prev.turns || 0) + 1 };
}
