# How the .drx file is put together

Needed only when changing `scripts/dehancer_drx.py`, or supporting another plugin or a new Dehancer version.

The layout was worked out by the [davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) project. It isn't documented by Blackmagic and may change.

## Outer file

XML with a `Gallery::GyStill` root. The clip grade is in `pClipFullVer`, the timeline-level grade in `pTrackVer`. Each has a `Body` in hex: one byte `0x81`, then a zstd frame holding a protobuf message. The generator writes a zstd frame of stored, uncompressed blocks. Resolve accepts it, and it avoids needing a zstd library.

## Plugin node

Inside the clip message, field 1 is the graph and each field 7 in it is a node. The node's field 10 is a list of entries, each with an id and a value:

| Entry id | Holds |
|---|---|
| `0xC0000001` | start marker |
| `0xC0000049` | plugin id string |
| `0xC000005E` | instance id string |
| `0xC0000063` | enable flag, written as 0 |
| `0xC0000087` | the settings, in field 21 |
| `0xC00000D2` | end marker |

The instance id has to be `OfxImageEffectContextFilter_<clip version DbId>_<node id>`, using the same `DbId` as the `LmVersion` element around it. Otherwise the node shows up but runs on defaults. Inside field 21 the plain `OfxImageEffectContextFilter` is used.

## Setting values

Field 21 holds the marker `0x4F4659`, the plugin id, the context, an enabled flag, and one field 5 for each setting: its name, then the value.

| Control | Value field |
|---|---|
| Slider | 2, 64-bit float |
| Checkbox or whole number | 3, integer |
| Dropdown with text ids, as Dehancer uses | 5, string |
| Dropdown stored by position | 4, zigzag index, empty for 0 |

The type has to match the control. A menu written as a plain number leaves the node in place, and Resolve reports success, but Dehancer then does nothing at all to the picture. A control name that the installed version doesn't know is just ignored.

Dehancer's control names are the same in Fusion. To list them, add Dehancer to a Fusion comp and read `INPS_ID` from each input's attributes. For a dropdown's options, read `INPIDT_ComboControl_ID`.
