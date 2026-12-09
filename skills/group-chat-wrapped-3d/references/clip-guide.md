# Optional: AI video clips instead of live 3D

The page renders its 3D live in the browser. That is real 3D with lighting and shadows, but it will not match the
polish of the original meme videos, which are offline renders or AI video. If the user wants that look, each scene
can show a pre-rendered clip instead: build with `build.py <work> --clips`, and the page looks for
`clips/<scene id>.mp4` in the site folder, fading it in over the 3D when it exists (muted, looped; the narrator and
captions still come from the page). Scenes without a clip keep the live 3D.

You cannot generate video yourself. What you can do is hand the user a clip guide: which services to try and one
prompt per scene. The picks below come from published comparisons and the tools' own pages, some vendor-written,
so present them as a shortlist to test on one scene, not a ranking, and tell the user to check current pricing.

## Three routes

| Route | Tools | Result | Trade-off |
|---|---|---|---|
| A. One-step meme generators | "In this town" generators such as MakeViral, Fableclip | A finished 9:16 video with voice and captions from a pasted script | Fastest, least control: specific named characters and props are hard to hold. One video, not per-scene clips. |
| B. Reference stills, then image-to-video (recommended) | Stills: any strong image model. Video: Kling (Elements, several reference images), Runway (one character), Veo (motion and physics) | One 5 to 10 second clip per scene with a consistent cast | One generation per scene plus retries. Needs a character sheet first. |
| C. Real 3D render | Blender or Roblox Studio, with a scene kit | Closest to the original videos | Slowest; needs a desktop. |

## Route B

1. **Character sheet.** One still per person, front three-quarter view, plain background, same wording each time:

   > Blocky toy-figure avatar in a low-poly 3D render: cube head with a simple painted smile and two dot eyes,
   > rectangular torso, straight block arms and legs, yellow skin. Wearing a [COLOUR] hoodie with "[NAME]" in gold
   > block letters on the chest and a matching [COLOUR] beanie. [ACCESSORY]. Soft studio light, clean plastic
   > materials, no logos, no text other than the name.

   Fill colour and accessory from the page's cast table (`hat: chef` is a white chef hat and apron, `headphones`
   black headphones, `cone` a gold party cone, `brim` a wide-brim hat, `band` a gold headband, `face: shades`
   black sunglasses and a flat mouth).

2. **Town plate.** One still of the empty set, reused as background reference:

   > Low-poly suburban street at night, small pastel houses with warm glowing windows, string lights between
   > poles, bright full moon and scattered stars, outdoor basketball court with a floodlight, low camera angle,
   > 9:16 vertical.

3. **Clips.** Image-to-video with the character stills as references. Ask for 9:16, 5 to 10 seconds, no on-screen
   text, no speech. End every prompt with: *"Low-poly 3D render, blocky toy-figure avatars, low camera angle, slow
   drone glide, 9:16 vertical, no text, no logos."*

4. **Per-scene table.** Write the user one row per scene: file name (`<scene id>.mp4`), the hook line read over
   it, a two-sentence prompt describing the mood, the set and what each avatar (by colour) does, and which tool to
   try first (Kling Elements when several friends are on screen). `sets.md` describes each bundled set; describe
   the same staging. A "huss" is an avatar swiping up on a phone and a small card flying off it: keep that
   gesture identical in every clip.

5. **Voice for a standalone video.** `vo/` holds every line already pitched up; `vo_natural/` holds the
   untreated recordings. In a video editor, use bold white one-word captions with a thick black outline and
   roughly one cut every 1.3 seconds.

## Cautions to pass on

- **Keep it original.** Describe "blocky toy-figure avatars", never a specific game, and use none of its logos,
  faces or assets.
- **Music.** The original videos use a commercial track the user has no rights to; pick a licensed loop.
- **Labels.** Leave the platform's AI label on anything posted.
- **Names.** The prompts put real first names on hoodies. If the user would rather not send those to another
  service, generate without names and let the page's cards carry them.
