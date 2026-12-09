# Group Chat Wrapped in 3D

A "Wrapped" for an Instagram group chat: a scroll-through 3D website in the blocky-avatar
"In this town... huss huss huss" meme style. Each scene plays by itself with a deep-voiced narrator, avatars of
the actual friends act out the stat, a card shows the numbers, and a phone at the side shows the real posts.

**Live example:** https://kaitokid.github.io/jibes-wrapped/

This repository holds two things:

- the example site (`index.html`, `vo/`, the two libraries), served by GitHub Pages
- **the Claude skill that makes one for any chat**: [`skills/group-chat-wrapped-3d/`](skills/group-chat-wrapped-3d/)

## Make your own

You need:

1. **Your Instagram export, in JSON format, with Messages included.** In Instagram: Settings, Accounts Center,
   Your information and permissions, Download your information. Pick *JSON* (not HTML) and include *Messages*.
   Menu names move around; the two things that matter are JSON and Messages. Instagram emails a zip.
2. **The name of the group chat.**
3. **A [ScrapeCreators](https://scrapecreators.com) API key**: one lookup per unique post or reel shared in the
   chat, plus one per reel for its transcript.
4. **An [ElevenLabs](https://elevenlabs.io) API key**: the narrator. A full show is roughly 7,000 characters; the
   free plan includes 10,000 a month.
5. **Claude with a shell**: Claude Code (terminal, desktop or web).

### Paste this into Claude

```text
Use the skill at https://github.com/KaitoKid/jibes-wrapped (folder skills/group-chat-wrapped-3d): clone the repo, copy that folder to ~/.claude/skills/group-chat-wrapped-3d, read its SKILL.md and follow it to make a 3D Wrapped for my Instagram group chat "<CHAT NAME>". My Instagram export is at <PATH TO THE ZIP OR FOLDER>. Our time zone is <e.g. America/Los_Angeles>. Ask me for my ScrapeCreators and ElevenLabs API keys when you need them, and tell me how many credits each step will use before spending them.
```

Fill in the three `<...>` parts. Claude will find the chat, look up the posts, work out what your chat is actually
about, write and stage the scenes, record the narrator, and hand you a link and a zip.

### Or install the skill yourself

```bash
git clone --depth 1 https://github.com/KaitoKid/jibes-wrapped /tmp/jibes-wrapped
```

```bash
mkdir -p ~/.claude/skills && cp -r /tmp/jibes-wrapped/skills/group-chat-wrapped-3d ~/.claude/skills/
```

Then start a new Claude Code session and say: `Make a 3D Wrapped for my Instagram group chat "<CHAT NAME>"`.

To add it to one project instead, copy the folder to `.claude/skills/` inside that project. For the Claude apps,
upload [`skills/group-chat-wrapped-3d.skill`](skills/group-chat-wrapped-3d.skill) where you manage your skills.

## What the skill does

| Step | What happens |
|---|---|
| Find the chat | Reads only the message JSON from the export (no photos or videos are unpacked) |
| Look up posts | Creator, caption, play count, length and speech transcript for every shared post (ScrapeCreators) |
| Tag topics | Claude reads each post and names its subject, so the show can say "it is mostly hot dogs" |
| Crunch | Who sends the most, who reacts to whom, reposts, catchphrases, night owls, monthly eras, and more |
| Write the show | 20 to 32 scenes: a hook line, a card, a 3D set and a cast for each |
| Record | Narration with word-level timing (ElevenLabs), so captions stay in sync at any playback speed |
| Build and check | One self-contained folder, tested in a headless browser on desktop and phone sizes |
| Ship | A Claude artifact link, a zip, or a GitHub Pages site |

## Before you share one

- The page shows your friends' first names, real numbers and real quotes from the chat. Anyone with a public link
  can read it. Ask the group first.
- Besides Claude itself, which reads the chat to do the work, two outside services see something: ScrapeCreators
  gets the links of the posts shared in the chat, and ElevenLabs gets the narration text, which includes first
  names and numbers.
- Keep API keys out of files and commits. The skill passes them as environment variables only and its build step
  refuses to produce a page that contains one.
- The avatars are original block figures. Do not add any game's logos, names or characters.

## Credits

3D with [three.js](https://threejs.org) and motion with [anime.js](https://animejs.com) (both MIT). Voice generated
with ElevenLabs. The "In this town" video format was popularised by @larpniverse.
