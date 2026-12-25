---
name: resolve-dehancer-nodes
description: Applies and controls the Dehancer Pro film emulation plugin on DaVinci Resolve's Color page from a script, with every slider and dropdown set and saved in the project. Use it whenever someone wants Dehancer, a film look, halation, bloom, film grain or a Kodak, Fuji or CineStill stock put on clips in Resolve, wants to change that look across a timeline, or says Dehancer settings reset, footage looks blown out or purple after reopening a project, or that scripts can't set an OFX plugin's controls. Also use it before putting Dehancer in a Fusion comp, because its dropdowns don't save there.
---

# Dehancer on Resolve's Color page

Resolve's scripting API can add a plugin to a clip but has no call for changing the plugin's controls on the Color page. Two obvious routes disappoint:

- `TimelineItem.AddEffect("ofx", ...)` adds Dehancer, but leaves it on its defaults with no way to change them.
- A Dehancer tool in a Fusion comp accepts `SetInput`, and looks right until the project is reopened or the timeline is duplicated. Then the dropdowns (input source, film, print, grain profile) go back to defaults while the sliders stay. The picture turns blown out or purple. Updating Dehancer to 7.3.4 does not fix this.

What works is writing a `.drx` grade file with the settings already inside, then applying it with `Graph.ApplyGradeFromDRX`. The scripts here do that.

## Needs

- DaVinci Resolve Studio with external scripting set to Local, or a Resolve MCP server that runs Python inside Resolve
- Dehancer Pro v7, installed and activated (`com.dehancer.film_pro.v7`)

Tested on Resolve Studio 21.2.2 on a Mac, with Dehancer Pro 7.0.1 and 7.3.4. Looks applied under 7.0.1 rendered the same after updating to 7.3.4. On another version, try one clip first.

## Steps

1. **Check the colour setup.** Read `colorScienceMode` and `colorSpaceTimeline` from the project. `inputSource` has to describe the picture arriving at the node. For a colour managed project with a DaVinci WG/Intermediate timeline that is `dvr_wg_intermediate`; for a plain Rec.709 timeline it is `rec_709_g22`. A mismatch is the usual reason for a purple or washed-out result.

2. **Protect what's there.** Applying a `.drx` replaces the clip's whole node tree. `apply_look.py` therefore adds a local version named "Dehancer" first, which keeps the earlier grade one click away. For a whole timeline, export the project as a `.drp` too. Use `--replace` only when updating a look that this skill put there.

3. **Write the look** as JSON. Start from `looks/warm-nostalgic.json`. `references/parameters.md` lists the control ids with their ranges and defaults, and all film and print names. Three habits matter:
   - Turn on a group with its `...Enabled` switch as well as setting its sliders. Halation, bloom, vignette, film developer, film compression and color head are off by default.
   - Set grain, halation and bloom profiles to `custom` when setting their sliders by hand.
   - Use `true`/`false` for checkboxes, not 1/0.

4. **Try one clip, and look at it.**
   ```
   python3 scripts/apply_look.py looks/warm-nostalgic.json --clips 1
   ```
   Inside an MCP server's Python, put `scripts/` on `sys.path` and call `apply(resolve, params, clips={1})`. If that Python can't see these files, paste in `scripts/dehancer_drx.py`; it is one file and builds with the standard library alone.

   `ok: true` only means that the node exists. Render a frame and look, because a wrong value is ignored without an error.

5. **Apply to the rest**, then adjust shot by shot. Give each shot its own values under `clips` in the look file, by clip number:
   ```json
   {"params": {"profileList": "kodak-gold-200"}, "clips": {"3": {"cameraExposureComp": -0.5, "inputTemperature": -10}}}
   ```
   `cameraExposureComp` is exposure in stops. Correct each shot's exposure and temperature this way so that the film settings can stay the same everywhere.

6. **Compare stills at full resolution.** A low timeline playback resolution softens previews and thins out grain. Set `perfProxyResolutionRatio` to `original` while judging, then put back the value that was there.

## Limits

- Settings can't change over time within a shot. Split the clip, or animate exposure and colour in Fusion, which runs before the Color page.
- One node per clip. To combine this with other nodes, build the tree once in Resolve and copy it with `CopyGrades`.
- To change one setting later, build the full look again and apply it with `--replace`. That also resets anything added to the node by hand.
- For a film gate with rounded edges and sprocket holes, use the Overscan controls in `references/parameters.md`. They need a version newer than 7.0.1.
- Any other border or matte belongs on a track above the footage, so that halation and grain don't spill over it. A still added with `AppendToTimeline` may land one frame long; stretch it with `SetEnd`.

## When something looks wrong

| What you see | Likely cause |
|---|---|
| Purple, washed out or blown out | `inputSource` doesn't match the timeline |
| The node is there but nothing changed | A setting has the wrong type for its control, or the plugin id or instance id differs in this version. Export a still of a hand-made Dehancer node as `.drx` and compare it using `dehancer_drx.py read` |
| Halation or bloom missing | `halationEnabled` or `bloomCorrectionEnabled` isn't on |
| Grain far too strong | `grainShadows`, `grainMidtones` and `grainHighlights` drive it. `grainAmount` does much less |
| It was fine until the project was reopened | Dehancer is in a Fusion comp. Move it here |

`references/drx-format.md` describes the file format. Read it only when changing the generator or supporting another plugin or version.
