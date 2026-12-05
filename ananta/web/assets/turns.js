// Guide turns in progress, keyed by conversation id. A turn keeps streaming when its view is left (local models can
// take minutes), so the person can read in the Library and come back to a finished reply.
import { streamMessage } from './api.js';

const turns = new Map();
const watchers = new Set();

export const getTurn = (cid) => turns.get(cid);
export const activeTurns = () => [...turns.values()].filter((t) => !t.done);
export function onTurnsChange(fn) { watchers.add(fn); return () => watchers.delete(fn); }
const notify = () => watchers.forEach((fn) => fn(activeTurns()));

/**
 * Starts a turn. Listeners added with turn.listen(fn) receive (event, turn) for every server event.
 * The turn object accumulates state so a view attaching late can render everything so far.
 */
export function startTurn(cid, content, { via = 'text', depth = null, title = '', stance = null } = {}) {
  const prev = turns.get(cid);
  if (prev && !prev.done) prev.ctrl.abort();
  const t = {
    cid, content, via, depth, title, stance, proposals: [],
    startedAt: Date.now(), stage: 'connecting', stageAt: Date.now(),
    draft: '', sources: [], notes: {}, safety: null, final: null, error: null, done: false, aborted: false,
    ctrl: new AbortController(), listeners: new Set(),
    listen(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); },
    abort() { this.ctrl.abort(); },
  };
  turns.set(cid, t);
  notify();
  const payload = { content, via };
  if (depth) payload.depth = depth;
  if (stance) payload.stance = stance;   // what would help right now (optional; see wellbeing.js)
  streamMessage(cid, payload, (ev) => {
    switch (ev.type) {
      case 'stage': t.stage = ev.stage; t.stageAt = Date.now(); break;
      case 'safety': if (!t.safety || ev.level === 'crisis') t.safety = ev; break;
      case 'sources': t.sources = ev.items || []; t.notes = ev.notes || {}; break;
      case 'delta': t.draft += ev.text || ''; break;
      case 'final': t.final = ev; break;
      case 'memory_proposal': t.proposals = ev.items || []; break;
      case 'error': t.error = ev.message || 'Something went wrong.'; t.errorStatus = ev.status; break;
      case 'done': t.done = true; t.aborted = !!ev.aborted; t.endedAt = Date.now(); break;
      default: break;
    }
    t.listeners.forEach((fn) => { try { fn(ev, t); } catch (e) { console.warn(e); } });
    if (ev.type === 'done') {
      notify();
      // keep the finished turn briefly so a view mounting right now still sees it; the server has stored it
      setTimeout(() => { if (turns.get(cid) === t) turns.delete(cid); }, 60000);
    }
  }, t.ctrl.signal);
  return t;
}
