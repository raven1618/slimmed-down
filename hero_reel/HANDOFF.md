# Orizon hero reel — handoff (Dec 4)

Goal: Instagram hero reel for Orizon AI Studio showing the Puma Energy convention job (9:16, ~40 s), Higgsfield-explainer energy adapted to the Orizon brand.

## Decisions locked by the user
- Only the work: no faces of the Orizon team. Speakers OK to show (permission covered); Roque / Paulo / Manuel appear subtly inside animated official photos, no name captions or dedicated shots.
- Brand: Orizon logo only (navy #1A2F40 + white; ring with orbiting top dot; corrected solid "I" in the wordmark: `hero_reel/storyboard/brand/`). Accent cyan #3EE0FF is a proposal, not confirmed.
- "ORIZON AI STUDIO" appears ONLY on the closing card. Window headers show step names only.
- Animate section = three camera dynamics: Roque archive animation (`roque_haedo/clips/R1.mp4`), oil-rig drone fly-by (`formento/dl_rig/rig4k.mp4`), truck → ship transition (`esfera_in/fisheye/J1J2_spin.mp4`).
- Official photos (Pixieset, animated on Higgsfield) are preferred over the phone footage.
- Music: `Hero_reel_soundtrack.mp3` (user's Suno track), 143.55 BPM, beat 0.418 s. Big hits 1.70 / 8.39 / 15.08 / 21.77 s, main drop 28.46 s.
- Logo intro: user prefers OUR Python animation (`logo_intro_v2.py`) over the Remotion-skill version (rejected). Order: top circle pops with a pulse → traces the ring and returns → centre circle pops → portal. Must be ~2 s max. `logo_intro_v5.py` = v2 compressed to 1.77 s, landing on the track drop at 28.46 s (audio starts at 26.69 s). Its render (`hero_reel/tests/Orizon_intro_v5.mp4`) was running when this session ended — re-run if missing/incomplete.
- Closing: reverse of the intro (out through the portal back to the logo).

## Files
- Storyboard (artifact "Orizon · Hero reel Puma"): `hero_reel/storyboard/` (16 shots, frames by `hero_reel/sb2_frames.py`).
- Intro renderers: `hero_reel/logo_intro_v2.py` (approved look, 10 s), `hero_reel/logo_intro_v5.py` (2 s version). Remotion source (rejected look): `hero_reel/remotion_src/`.
- Tests: `hero_reel/tests/`.
- Skills in the repo (`.claude/skills/`): remotion-motion-graphics, bang-motion, multicam, kinetic-multicam (all reviewed, no injection found). User found the Remotion-skill result worse than ours.
- Source material (scratchpad of the old session, NOT persistent): official photos were from https://iconico.pixieset.com/pumaenergy-1/ (sections sociales, conferencia, deco, experencia; best picks: experencia 13–16, conferencia 0/32/73/77/119/131/137/141, sociales 245–249). Phone videos + process photos: Drive folder 1f39iLaP21-xVf0vQ-pax3jt8yeg-4tk3. Puma masters: `review_dec02/masters_7296/`, `review_nov28/masters_4k/`.

## Next step (user's request)
Block comps for EVERY shot, camera movement and transition of the reel, to use as visual prompts for generation (Higgsfield), and the list of frames that still have to be generated. Rules: state Higgsfield cost before spending; prompts written with the image-prompt-helper / seedance-multishot-prompter skills and pasted in full in chat.
