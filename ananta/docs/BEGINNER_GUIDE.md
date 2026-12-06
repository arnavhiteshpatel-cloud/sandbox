# Ananta: a beginner's guide

This guide is for someone who has never used Ananta. It explains what it is, how to install it and how to get the
most from a conversation. Installation details are in [INSTALL.md](INSTALL.md), and fixes for common problems in
[TROUBLESHOOTING.md](TROUBLESHOOTING.md).

> **Not yet tested on a Mac or an iPhone.** Ananta was built and tested in a Linux container. Expect small surprises
> on the first install, and please report them.

## 1. What Ananta is, and what it is not

Ananta is a private companion for thinking through life with the help of Hindu scripture. You describe what is
on your mind in your own words: a conflict at home, a hard decision, grief, guilt, doubt. Ananta tries to
understand your situation, finds passages from its library (the Bhagavad Gītā, the Mahābhārata, the Upaniṣads, the
Rāmāyaṇa, the Yoga Sūtra, saints' poetry and classical commentaries), and writes a reflection that connects them
to your life.

It **is**:
- a guide that shows you the passages it draws on, so you can read them yourself;
- careful to separate four things:
  - what a text says;
  - how a classical commentator such as Śaṅkara or Rāmānuja read it;
  - what a tradition teaches;
  - its own suggestions;
- private: it runs on your Mac, needs no account and no subscription, and works without the internet once
  installed.

It is **not**:
- God, Bhagavān, a guru or a priest. It is instructed never to speak as a deity or to claim to know God's will,
  your karma or your destiny. The local model can still slip; if it ever seems to, it is wrong;
- a therapist, doctor, lawyer or emergency service;
- always right. It runs on a small language model on your own computer, and it can misread a verse or miss what
  matters to you. Always check its sources, and weigh what it says against your own judgement and the people
  you trust.

## 2. Install it

Follow [INSTALL.md](INSTALL.md): download the folder, double-click **Install Ananta.command**, and wait. The
installer chooses the language model that fits your Mac's memory. On a 24–36 GB Mac it downloads roughly 20 GB in
all, once (the model is 16 GB; the full list is in INSTALL.md › What is downloaded).

When it finishes, Ananta opens in your default browser, already signed in (the address is
`http://127.0.0.1:8765`). Later, open it from Spotlight by typing "Ananta" (or from Applications, or the Dock if you
drag it there). Always open it this way: the Ananta app signs your browser in with a one-time link that works once,
within two minutes, so that other accounts on the same Mac cannot read your conversations. The browser then stays
signed in for 30 days after you last used it. If a page says "Open Ananta from its app" or "This link has expired",
open the Ananta app again (or run `.venv/bin/python -m ananta.cli open` in Terminal, in the folder below). To check that everything is in order, open Terminal and run:

```bash
cd ~/Library/Application\ Support/Ananta/app && .venv/bin/python -m ananta.cli doctor
```

## 3. Your first conversation

1. On the home page, write what is on your mind. Write it as you would to a wise friend; there is no need for
   special words. If it is hard to begin, tap one of the starting points ("Someone I trusted hurt me", "I've
   lost someone", …). They only put a few words in the box for you to continue.
2. Optionally, choose **What would help right now?**:
   - *Just listen*
   - *Help me think*
   - *What scripture says*
   - *Something practical*

   This tells Ananta what kind of reply you want this time.
3. Send. A reply on a local model takes time. How long on a Mac has not been measured; estimates from other
   people's measurements suggest about a minute on a recent Mac with 24 GB or more, and longer on smaller or older
   Macs and in long conversations. You see each stage while it works.

**Tips for better replies**
- Give the real details: who is involved, what happened, what you are torn between. Ananta is built to keep track
  of them across a long conversation, but how well a local model does this has not been measured, so check
  **What I understood** now and then.
- Correct it when it gets something wrong ("No, it was my sister, not my wife"). A correction made in **What I
  understood** is saved as something you stated, and the next reply reads it.
- Ask follow-ups: "What would Rāmānuja say?", "Is there a story about this?", "How do I actually do that
  tomorrow?"
- **Deeper reflection** (Settings › Depth) makes Ananta draft, critique and revise each reply. It is slower.
  Whether it gives better replies has not been measured.

## 4. Reading a reply

- The reply is Ananta's own reflection, in its own words. It is headed so you never mistake it for scripture.
- Numbered markers like [1] point to **source cards** under the reply. Each card says whose words it holds:
  - *Scripture* (in translation, or the original text);
  - *a commentator's reading* (e.g. Śaṅkara);
  - *Ananta's own note* (not scripture).

  It also says, where known, who is speaking to whom ("Kṛṣṇa to Arjuna"). Tap a card to read the whole passage
  in the library.
- Quiet tinted notes in the text, such as "(wording not found in the sources)" or "(source [2] does not say
  this)", come from Ananta's checker, which compares the reply with the passages it cites. Tap one for an
  explanation. Treat a flagged sentence as unsupported.
- When a reply offers one small practice, it is repeated under the reply as "One thing you could try". There is no
  schedule to keep and no streak to maintain.

## 5. What Ananta understood, and what it remembers

- **What I understood** (the note icon at the top, or the link under the newest reply) shows, in plain words, what
  Ananta has gathered about your situation in this conversation. You can change or remove any item. The next reply
  uses your correction.
- **Memory across conversations** is **off** until you turn it on (Settings › Memory, or the Memory page). When it
  is on:
  - Ananta can offer to remember something, but nothing is kept until you tap *Remember this*;
  - you can see, edit, export or delete everything it remembers, or delete a single conversation.
- **Private session** (the toggle on the home page) is a conversation that is never saved to disk. When you close
  it, it is gone.

## 6. Privacy

- Everything stays on your Mac: your conversations, Ananta's notes, your memory, your journal. The language model
  runs locally through Ollama.
- Nothing is sent to any company by default. An optional cloud model (your own Anthropic API key, billed to you)
  exists for people who want it. It is **off** by default, and it can only be turned on from the Mac itself, after
  a screen that shows exactly what would be sent and to whom. Ananta works fully without it.
- Use on your iPhone is optional. When it is on, Ananta answers devices on the Wi-Fi or Ethernet network your Mac
  is connected to, and only after you pair them; turn it off before joining public or work Wi-Fi (see
  [IPHONE.md](IPHONE.md)).
- On a Mac shared with others, each person's Ananta is their own: another macOS account cannot open yours.
  Programs running under your own account could read your data, as they can read any of your files.

## 7. If you are in crisis

Ananta looks for signs that someone may be in danger: thoughts of suicide, self-harm, abuse or violence at home,
or a medical emergency. When it sees them, it puts your safety first and shows helplines. It can miss them,
especially indirect words and languages other than English, Hindi and Gujarati. Set your region in
Settings › Region so the right numbers appear first. **Ananta is not an emergency service.** If you or someone
else is in immediate danger, call your local emergency number (112 in India, 911 in the US, 999 in the UK, 000 in
Australia) or go to the nearest emergency department.

## 8. The library

The **Library** tab lets you read the texts themselves:
- every edition shows its translator, date and licence;
- many verses carry the original Sanskrit beside the translation, and commentaries sit next to the verses they
  explain;
- some older scanned translations are kept for study only. Ananta does not quote them in conversation, because
  their scanned text contains errors.

## 9. Voice

Tap the microphone to speak instead of typing, and the speaker icon to hear a reply. Settings › Voice has the
voice, speed and language options. Speech recognition and the voices run on your Mac. Sanskrit pronunciation by
the local voices is approximate.

## 10. When something goes wrong

- **Slow replies:** close other large apps, turn off Deeper reflection, or choose the faster profile
  (INSTALL.md › profiles explains the three profiles and restarting Ananta afterwards):

  ```bash
  cd ~/Library/Application\ Support/Ananta/app && .venv/bin/python -m ananta.cli profile fast
  ```
- **"The model is not running":** open the Ollama app, or restart your Mac.
- **A wrong or strange answer:** say so in the conversation, check the source cards, and correct "What I
  understood". Ananta can be wrong; its sources are there so you can check.
- Everything else: [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
