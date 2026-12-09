# Shipping it

`build.py` leaves three things in the work folder. Which you use depends on what the user asked for.

| Output | What it is | Phone panel |
|---|---|---|
| `index.html` + `vo/*.mp3` | The artifact version. Loads three.js and anime.js from cdnjs. | Link cards (artifacts cannot load Instagram's frames) |
| `site/` | Self-contained copy with the libraries bundled and `.nojekyll`. | Real Instagram embeds |
| `site.zip` | `site/` zipped, to send to the user. | Real Instagram embeds |

Run `node scripts/check.js <work>/site/index.html` once more on the final build before any of this.

## Before anything public

The page contains friends' first names, real numbers and real chat quotes, and anyone with a public link can read
it. Tell the user that in one sentence and let them choose: private artifact, link shared with the friends, or
fully public. Do not make it public on your own initiative.

## Claude artifact

Publish `index.html` together with every file in `vo/` (keep the `vo/` folder in the served paths: the page loads
`vo/<scene>.mp3`). Artifacts start private; sharing is the user's action. When republishing after an edit, send
`index.html` plus only the clips that changed.

Things that behave differently inside an artifact: sound needs one click (the start button does this), Instagram
frames are blocked (hence link cards), and the phone's remembered position may not persist between visits.

## Zip

Send `site.zip`. The user can open `index.html` locally for the 3D and voice; the Instagram embeds in the phone
need the page to be online (some browsers block them on `file://`).

## GitHub Pages

1. The user creates a repository (public, on a free plan) and gives this session push access to it. A session
   cannot create repositories for them.
2. Put the contents of `site/` at the repository root, commit, and push to `main`.
3. Pages has to be switched on once. If you can call the GitHub Pages API, set the source to `main`, `/`.
   If that call is not allowed from the session, push the same commit to a branch named `gh-pages`:
   GitHub publishes that branch automatically. Otherwise ask the user to open Settings, Pages, Deploy from a
   branch, `main`, `/ (root)`.
4. The site appears at `https://<user>.github.io/<repo>/` within a minute or two. Fetch it and run `check.js`
   against the live URL.

Before pushing: confirm no key is in the tree (`build.py` checks the page; also grep the folder), and check the
commit author. A personal email in commit metadata becomes public with the repository; offer the GitHub noreply
address instead.

Any other static host (Netlify, Cloudflare Pages, an S3 bucket) works the same way: upload `site/`.

## After shipping

Tell the user what you could not verify: you cannot hear the narration (names and unusual words may be
mispronounced; fix with `voice.py --say`), and headless checks do not replace opening it on a real phone.
