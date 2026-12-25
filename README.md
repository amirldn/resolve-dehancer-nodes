# Dehancer on Resolve's Color page, from a script

These scripts put Dehancer Pro on clips in DaVinci Resolve as a normal Color page node, with the sliders and dropdowns set the way you want and saved in the project.

## The problem

Resolve's scripting API can add a plugin to a clip, but it can't change the plugin's controls on the Color page. If you put Dehancer in a Fusion comp instead, a script can set it, but the dropdowns (input source, film, print, grain profile) go back to their defaults when you reopen the project. The picture then looks blown out or purple.

A `.drx` file is a saved Resolve grade. These scripts write one with the Dehancer settings already inside, then ask Resolve to apply it.

## Requirements

- DaVinci Resolve Studio
- Dehancer Pro v7, installed and activated with your own licence
- Python 3

You don't need any Python packages to build or apply a look. Reading a grade that Resolve saved needs Python 3.14 or later, or `pip install zstandard`.

Tested on Resolve Studio 21.2.2 on macOS with Dehancer Pro 7.0.1 and 7.3.4. Windows and Linux are untested.

## Quick start

1. In Resolve, open Preferences > System > General and set "External scripting using" to Local.
2. Open your project and the timeline you want to change.
3. In a terminal, run:

   ```
   git clone https://github.com/amirldn/resolve-dehancer-nodes.git
   cd resolve-dehancer-nodes
   python3 scripts/apply_look.py looks/warm-nostalgic.json --clips 1
   ```

4. Look at the first clip on the Color page. If it looks right, run the command again with the other clip numbers, such as `--clips 2,3,4`.

The example look is made for a DaVinci Wide Gamut / Intermediate timeline. For a plain Rec.709 timeline, change `inputSource` in the look file to `rec_709_g22` first. If this setting doesn't match the timeline, the picture can look purple or washed out.

Without `--clips`, every clip on video track 1 is changed. Use `--track 2` for another track and `--timeline "Name"` for a timeline that isn't the current one.

## Look files

A look is a JSON file. Any control you leave out keeps its Dehancer default.

```json
{
  "params": {
    "inputSource": "rec_709_g22",
    "profileList": "kodak-gold-200",
    "halationEnabled": true,
    "halationProfileSelector": "custom",
    "halationOpacity": 60
  }
}
```

- Use `true` and `false` for switches, not 1 and 0. The scripts refuse anything else.
- Some groups, such as halation, bloom and vignette, are off until you set their `...Enabled` switch to `true`.
- Set the grain, halation or bloom profile to `custom` when you set its sliders yourself.

[references/parameters.md](references/parameters.md) lists the control names, ranges, defaults and film stocks.

### Different values for some clips

Add `clips` to the look file, using clip numbers counted from 1 along the track. These values are used on top of `params` for that clip only.

```json
{
  "params": {
    "inputSource": "rec_709_g22",
    "profileList": "kodak-gold-200"
  },
  "clips": {
    "3": {"cameraExposureComp": -0.5, "inputTemperature": -10}
  }
}
```

`cameraExposureComp` is exposure in stops.

## What happens to your existing grade

Applying a look replaces the clip's whole node tree. By default, the script first adds a new local grade version called "Dehancer" to each clip, so your earlier grade stays available under its old version.

`--replace` skips that step and overwrites the current grade. Use it to update a look that you applied with this script.

Before changing a whole timeline, export the project as a backup.

## Build or read a grade file

You can also make a `.drx` without Resolve open, or see the plugin settings inside one:

```
python3 scripts/dehancer_drx.py build looks/warm-nostalgic.json my-look.drx
python3 scripts/dehancer_drx.py read my-look.drx
```

`build` uses `params` only and ignores `clips`. It assumes a 1920 x 1080 frame unless you add `--width` and `--height`.

## Use it as a Claude skill

This folder is also a skill for Claude, Anthropic's AI assistant. A skill is a set of instructions that Claude reads when a task calls for it. Here they are in `SKILL.md`.

For Claude Code, clone the repository into your skills folder:

```
git clone https://github.com/amirldn/resolve-dehancer-nodes.git ~/.claude/skills/resolve-dehancer-nodes
```

Then ask for what you want, such as "put a warm Kodak look on this timeline with Dehancer". Claude has to be able to run commands on the computer where Resolve is open, or use a Resolve MCP server that runs Python inside Resolve.

## Limits

- Settings can't change over time within a clip.
- The script makes one node per clip and removes any others from that grade version.
- To change one setting, edit the look file and apply the whole look again.
- Resolve ignores some wrong values without an error. The scripts check the main dropdowns, but not film stock names, control names or slider ranges. Always look at a frame.
- The `.drx` format is undocumented, so another version of Resolve or Dehancer may need changes. Try one clip first.

`SKILL.md` has a table of common problems. [references/drx-format.md](references/drx-format.md) describes the file format.

## Tests

```
python3 -m unittest discover tests
```

The tests cover building, reading and applying grades, using a stand-in for Resolve. They don't need Resolve or Dehancer.

## Credit and licence

The `.drx` layout comes from the work of [davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) (MIT). This project is also under the MIT licence. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

This is an unofficial project, not affiliated with Dehancer or Blackmagic Design. It contains no plugin code.
