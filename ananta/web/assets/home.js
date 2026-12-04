// Home: a calm, uncluttered invitation to begin.
import { h, toggle, toast, fmtElapsed } from './ui.js';
import { mark, icon } from './icons.js';
import { post } from './api.js';
import { state, prefs, setPref, rememberPrivate } from './store.js';
import { go } from './router.js';
import { composer } from './composer.js';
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
        state.pending = { cid: conv.id, text, via };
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
      h('div.home-private', priv, privHint),
      h('nav.home-links', { 'aria-label': 'Sections' },
        h('a', { href: '#/conversations' }, 'Conversations'),
        h('a', { href: '#/library' }, 'Library'),
        h('a', { href: '#/study' }, 'Study'),
        h('a', { href: '#/settings' }, 'Settings'))));

  requestAnimationFrame(() => { if (window.matchMedia('(pointer: fine)').matches) comp.focus(); });

  return {
    el, title: 'Ananta', topbar: false, bodyClass: 'is-home',
    destroy() { comp.destroy(); offTurns(); clearInterval(timer); },
  };
}
