// Home: a calm, uncluttered invitation to begin.
import { h, toggle, toast, fmtElapsed } from './ui.js';
import { mark, icon } from './icons.js';
import { post } from './api.js';
import { state, prefs, setPref, rememberPrivate } from './store.js';
import { go } from './router.js';
import { composer, stanceChooser } from './composer.js';
import { STARTERS, STANCES } from './wellbeing.js';
import { activeTurns, onTurnsChange } from './turns.js';

const INVITATIONS = ['What is on your mind?'];

export async function homeView() {
  let starting = false;
  const comp = composer({
    big: true,
    placeholder: 'Write freely — a worry, a question, a verse you are thinking about…',
    label: 'What is on your mind?',
    micMode: 'voice-mode',
    voiceHref: '/voice',
    initial: state.prefill || '',
    onSend: async (text, via) => {
      if (starting) return;
      starting = true;
      const priv = prefs().privateDefault;
      try {
        const conv = await post('/api/conversations', priv ? { private: true } : {});
        if (conv.private) rememberPrivate(conv);
        state.pending = { cid: conv.id, text, via, stance: stance.value() };
        go('/c/' + encodeURIComponent(conv.id));
      } catch (e) {
        comp.setText(text);
        toast(e.message, { timeout: 6000 });
      } finally {
        starting = false;
      }
    },
  });
  state.prefill = null;
  const stance = stanceChooser({ stances: STANCES });

  // Gentle starting points for when it is hard to begin: they only put words in the box, to continue or change.
  const starters = h('div.starters', { role: 'group', 'aria-labelledby': 'starters-label' },
    h('p.starters-label#starters-label', 'If it is hard to begin'),
    h('div.starter-list', STARTERS.map((st) => h('button.starter', { type: 'button', onclick: () => {
      comp.setText(st.text);
      comp.focus();
      const ta = comp.textarea;
      ta.setSelectionRange(ta.value.length, ta.value.length);
      syncHome();
    } }, st.label))));

  const priv = toggle('Private session', prefs().privateDefault, (on) => {
    setPref('privateDefault', on);
    privHint.textContent = on ? 'Nothing from this conversation will be saved.' : '';
  }, { id: 'private-toggle' });
  const privHint = h('p.private-hint', { 'aria-live': 'polite' }, prefs().privateDefault ? 'Nothing from this conversation will be saved.' : '');

  const working = h('div.home-working');
  const drawWorking = () => {
    const t = activeTurns()[0];
    working.replaceChildren(t ? h('a.working-pill', { href: `#/c/${encodeURIComponent(t.cid)}` },
      h('span.breath.small-breath', { 'aria-hidden': 'true' }),
      h('span', 'A reply is being written'), h('span.faint', ` · ${fmtElapsed((Date.now() - t.startedAt) / 1000)}`), icon('arrowRight', { size: 16 })) : '');
  };
  drawWorking();
  const offTurns = onTurnsChange(drawWorking);
  const timer = setInterval(drawWorking, 1000);

  const el = h('div.home',
    h('div.home-inner',
      h('header.home-brand', mark({ size: 34 }), h('span.wordmark', 'Ananta')),
      working,
      h('h1.home-invite.serif', INVITATIONS[0]),
      comp.el,
      stance.el,
      h('div.home-private', priv, privHint),
      starters,
      h('nav.home-links', { 'aria-label': 'Sections' },
        h('a', { href: '#/conversations' }, 'Conversations'),
        h('a', { href: '#/library' }, 'Library'),
        h('a', { href: '#/study' }, 'Study'),
        h('a', { href: '#/settings' }, 'Settings'))));

  // Calm first screen: the stance choice appears once there is something to send; starting points step aside.
  const syncHome = () => {
    const typed = !!comp.textarea.value.trim();
    stance.el.hidden = !typed;
    starters.hidden = typed;
  };
  comp.textarea.addEventListener('input', syncHome);
  syncHome();

  requestAnimationFrame(() => { if (window.matchMedia('(pointer: fine)').matches) comp.focus(); });

  return {
    el, title: 'Ananta', topbar: false, bodyClass: 'is-home',
    destroy() { comp.destroy(); offTurns(); clearInterval(timer); },
  };
}
