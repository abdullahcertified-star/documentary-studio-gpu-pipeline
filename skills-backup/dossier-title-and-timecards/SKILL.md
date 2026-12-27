---
name: dossier-title-and-timecards
description: Creates minimalist Sarajevo-1914-style animated Starting Intros, Time-Jump/Flashback Date Cards, and Ending Outros on a bare dark charcoal-sepia archival desk with typed Courier Prime kicker text, huge rolling serif year/title, crisp crimson-red circular dot, and outward-growing hairline rules. Use on every documentary video for intros, time jumps, and outros.
---

# Dossier Title, Time-Jump Cards & Outro Style (Sarajevo 1914 Format)

## Visual Signature (Mandatory Default)
Match the iconic **Sarajevo 1914** minimalist case-file aesthetic on a **bare dark charcoal-sepia desk** (`#0F0C09`–`#16120E`, heavy vignette, subtle 35mm film grain — NO busy photo clutter behind the card, NO plastic boxes):

1. **Top Kicker Line (Typewriter):**
   - Font: `Courier Prime` / `Consolas` Bold, ALL CAPS, tracking `+0.08em`, warm cream `#EFE6D2`, `~28–32 px`.
   - Format: `<DATE> · <PLACE> · <TIME/TAG>` (e.g. `24 NOVEMBER · CULVER CITY · 08:30 AM` or `28 JUNE · SARAJEVO · 11:00`).
   - Animation: types out at `16–22 chars/s` with soft `key0–key3` clicks and blinking `_` cursor.

2. **Center Hero Year / Title (Huge Bold Serif):**
   - Font: `Libre Baskerville` / `Georgia Bold`, `~190–210 px` for years (or `~92–116 px` for documentary titles), warm cream `#EFE6D2`, subtle soft drop shadow.
   - Animation (Time Jumps): **rolls smoothly** from the previous year → target year (forward OR backward in time — e.g. `2014 → 2013`, `1953 → 1951`, `1971 → 1980`) with cubic ease-out, landing with a crisp `stamp` thump (no looping `projector` noise!).
   - Animation (Titles): smooth soft opacity/scale settle (`0.96 → 1.0`).

3. **Crimson-Red Circular Period Dot:**
   - Single solid circle `#B8262B` placed right after the baseline end of the hero year/title.
   - Pops in on the exact frame the year finishes rolling (paired with the `stamp` thump).

4. **Symmetrical Growing Hairline Rules:**
   - Two thin horizontal cream rules (`2–3 px`, `#EFE6D2` at `~55%` opacity) flanking the hero year/title on left and right.
   - Grow smoothly outward from center over `0.45–0.65 s` (`ease_out`).

## Three Required Uses in Every Documentary
1. **Starting Intro (`4.5–6.0 s` before Chapter 1):**
   - Kicker: `<DATE> · <PLACE>` (types in — **NO** `CASE FILE · RANAsVFX ARCHIVES` or channel branding!)
   - Hero: `<YEAR>.` or `<DOCUMENTARY TITLE>.` + red dot + growing hairline rules
   - Hold `2.0 s` → smooth fade/burn into Scene 01.
2. **Date, Old-Time & Day Interstitial Cards (`2.0–3.2 s` — Mandatory Card-First → Photo-Next):**
   - **Whenever narration mentions ANY date, past/old time, year, specific day, or time of day** (e.g., *"28 June..."*, *"aath June 2021, subah 6 baje..."*, *"teen saal peeche, March 2018..."*, *"chand mahine baad..."*, *"1980 mein..."*), **ALWAYS show the opaque bare dark-desk Sarajevo-1914 card FIRST**, **THEN** cut/fade cleanly to reveal that scene's actual photograph — **never skip the card and never hide/replace the photo**.
   - Card layout (matching `28 JUNE · SARAJEVO · 11:00` / `1914.`): typed uppercase `Courier Prime` kicker (`<DAY/DATE> · <PLACE> · <TIME>`), huge cream serif hero `<YEAR/TIME>.` (rolling smoothly from previous year → target year when jumping in time), crimson-red circular dot `#B8262B` popping in on landing, and symmetrical outward-growing hairline rules.
3. **Ending Outro (`4.5–6.0 s` after the final spoken sentence):**
   - Kicker: `<SHORT STATUS / DATE>` (e.g., `24 NOVEMBER 2014` or `1953 – 2013` — **NO** `CASE FILE · RANAsVFX ARCHIVES` or channel branding!)
   - Hero: `<YEAR SPAN>.` or `<CLOSING TITLE>.` + red dot + growing hairline rules
   - Hold `2.2 s` → slow fade to black.

## Audio SFX Rules
- Typewriter `key0–3` during kicker typing, subtle `carriage` ding on line finish, crisp `stamp` thump when the red dot lands, soft `tick` accents during year rolling.
- **NEVER** include looping `projector` background noise.

## GPU Rendering & Branding Rules
- **NO Blender** — render Intros, Time-Jump Cards, and Outros directly inside the **ModernGL (`OpenGL 3.30`)** overlay pipeline (dirty-flag cached RGBA texture) paired with **AMD `h264_amf vbr_peak 6M`, `yuv420p`**, `1920×1080`, `30 fps`.
- **NO channel branding** (`CASE FILE · RANAsVFX ARCHIVES` or studio name) on Intros or Outros — keep only the real date/place/year/title + crimson dot + growing hairline rules.
- **Topic-specific hero images & famous names:** Always include a dedicated set of authentic subject/brand-specific visuals **AND** depict famous names, agencies, platforms, brands, or iconic places directly in the image whenever they appear in the script (e.g., `Hansa Market`, `AlphaBay`, `Silk Road`, `Europol`, `FBI`, `Tor Browser`, `Bitcoin`, `Sony Pictures` gate/logo/signage, etc.) so every key name mentioned in narration is unmistakably recognizable on screen.

## Map Clarity & Never-Hide-Photos Rule (Mandatory)
1. **NEVER hide or replace a scene's photo with a map!** Whenever a scene triggers a map beat, show **BOTH**:
   - **First:** the animated map (`~2.8–3.5s`, or first ~45% of the scene), **THEN** smoothly cut/fade to that scene's actual photograph for the remaining duration so every single generated image is visibly shown on screen.
2. **Sarajevo-1914 Glowing Archival Map Style (Mandatory Visual Look):**
   - **Tight regional zoom** whenever possible so target countries fill the frame dramatically (use full world zoom only for multi-continent routes).
   - **Textured warm parchment land** (`paper.jpg` grain overlaid) vs. **deep dark charcoal-sepia ocean (`#1C1814`)** with heavy dark vignette.
   - **Glowing colored country fills with soft outer halo/blur:** primary/attacker/key region in **glowing crimson-red** (`#C82D2E` translucent fill + Gaussian outer glow) and secondary/target/allied region in **glowing steel-blue** (`#5C82A8` translucent fill + soft outer glow).
   - **Bold directional arrows & dashed curved paths** with crisp arrowheads, clean city labels (`VIENNA`, `Sarajevo`, `Belgrade`) printed straight on the map, and **typed red/black redaction-tape callouts** (`JULY 28: WAR ON SERBI_`) pointing right at the active move.
3. **Sarajevo-1914 Explanation Text on Photos:**
   - Place crisp **stacked redaction-tape labels** (red for key alerts/names, dark charcoal for context/date), **short callout pointers**, and a **clean lower-third explanation strip** directly on photos so every beat is effortlessly clear even without audio.
