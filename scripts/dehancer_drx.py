#!/usr/bin/env python3
"""Build and read DaVinci Resolve .drx grades that hold one Color page node running Dehancer Pro.

Resolve's scripting API can apply a .drx grade but cannot set a plugin's controls on the Color
page. This writes the .drx itself, with every Dehancer slider and dropdown already inside it.

    python3 dehancer_drx.py build look.json out.drx [--width 1920 --height 1080]
    python3 dehancer_drx.py read  grade.drx

Building needs only the standard library. Reading a grade saved by Resolve needs a zstd decoder:
Python 3.14+, or `pip install zstandard`.

The .drx layout was learned from github.com/samuelgursky/davinci-resolve-mcp (MIT); see THIRD_PARTY_NOTICES.md.
"""
import argparse, json, re, struct, sys, time, uuid

PLUGIN_ID = "com.dehancer.film_pro.v7"
CONTEXT = "OfxImageEffectContextFilter"

# Controls the plugin declares as whole numbers. Checkboxes are passed as true/false instead.
INT_PARAMS = {
    "filmDamageGroupDust_amount", "filmDamageGroupHairs_amount", "filmDamageGroupScratches_amount",
    "filmDamageGlobalPeriod", "filmBreathPeriod", "gateWeavePeriod",
}
CHOICES = {
    "inputSource": "rec_709_g22 rec_2020_g22 apple_gamma aces_cct_ap1 dvr_wg_rec709 dvr_wg_intermediate cineon_log camera".split(),
    "printProfileList": ["linear", "cineon:film-log", "fujifilm:fujifilm-3513-print-film:fujifilm:color-print-film",
                         "kodak:2383:kodak:print-film", "kodak:endura-glossy:paper"],
    "grainProfileSelector": "custom 8mm50 8mm250 8mm500 16mm50 16mm250 16mm500 35mm50 35mm250 35mm500 65mm50 65mm250 65mm500".split(),
    "halationProfileSelector": "custom 8mm 8mm_no_remjet 16mm 16mm_no_remjet 35mm 35mm_no_remjet 65mm 65mm_no_remjet".split(),
    "bloomProfileSelector": "custom 8mm 16mm 35mm 65mm".split(),
    "filmBreathProfileSelector": "custom 8mm 16mm 35mm 65mm".split(),
    "gateWeaveProfileSelector": "custom 8mm 16mm 35mm 65mm".split(),
    "filmDamageGlobalPresetSelector": "custom super_8mm super_16mm super_35mm 65_70mm".split(),
    "overscanGateSelector": """film_gates_super_8mm_133 film_gates_standard_16mm_137 film_gates_super_16mm_166 film_gates_ultra_16mm_185
        film_gates_academy_super_35mm_137 film_gates_widescreen_35mm_185 film_gates_ultra_panavision_65mm_276""".split(),
    "overscanGateShapeShapeSelector": "film_gate_neat_normal film_gate_neat_sharp film_gate_neat_rounded film_gate_empty".split(),
    "precisionComputation": ["half", "normal"],
}
# Menus that Resolve stores by position. Written as a plain number instead, the node still shows up and
# Resolve reports success, but Dehancer does nothing at all to the picture.
MENUS = {
    "colorMode": ["Normal", "Luma"],
    "grainResolutionType": ["Negative", "Positive"],
    "grainTypeGenerator": ["Analogue", "Noise"],
    "overscanPerforationType": ["Negative", "Positive", "OFF"],
    "overscanOrientation": ["Vertical", "Horizontal"],
}
TEXT_PARAMS = {*CHOICES, "profileList", "inputVendorId", "inputModelId", "inputFormatId"}
SWITCHES = {
    "grainIsClustered", "halationMaskMode", "bloomMaskMode", "printCorrectionFilmEmulation", "gateWeaveKeepSize", "colorHeadGang",
    "filmDamageAmountJitter", "overscanGateChangingOn", "overscanFlip", "vignetteMaskMode", "vignettePositionInteraction",
}


def is_switch(name):
    return name in SWITCHES or name.lower().endswith("enabled")


# ---- protobuf writing -------------------------------------------------------------------------
def _varint(n):
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    out.append(n)
    return bytes(out)


def _int(field, n):
    return _varint(field << 3) + _varint(n)


def _bytes(field, *parts):
    b = b"".join(p.encode() if isinstance(p, str) else p for p in parts)
    return _varint(field << 3 | 2) + _varint(len(b)) + b


def _double(field, x):
    return _varint(field << 3 | 1) + struct.pack("<d", x)


def _float(field, x):
    return _varint(field << 3 | 5) + struct.pack("<f", x)


# ---- zstd -------------------------------------------------------------------------------------
def _zstd_store(data):
    """Wrap data in a valid zstd frame made of uncompressed blocks, so no zstd library is needed."""
    out = bytearray(b"\x28\xb5\x2f\xfd\xa0" + struct.pack("<I", len(data)))
    size = 1 << 17
    chunks = [data[i:i + size] for i in range(0, len(data), size)] or [b""]
    for i, c in enumerate(chunks):
        out += struct.pack("<I", (i == len(chunks) - 1) | len(c) << 3)[:3] + c
    return bytes(out)


def _zstd_load(data):
    try:
        from compression import zstd
        return zstd.decompress(data)
    except ImportError:
        pass
    try:
        import zstandard
    except ImportError:
        raise SystemExit("Reading a .drx needs Python 3.14+ or: pip install zstandard")
    return zstandard.ZstdDecompressor().decompressobj().decompress(data)


# ---- building ---------------------------------------------------------------------------------
_MARK = _bytes(1, _int(1, 0xC0000001), _bytes(2, _int(2, 2)))


def check(params):
    """Raise ValueError for a value that Resolve would accept silently and Dehancer would then ignore."""
    for name, value in params.items():
        options = CHOICES.get(name) or MENUS.get(name)
        if options:
            if value not in options:
                raise ValueError(f"{name}: {value!r} is not one of {', '.join(options)}")
            continue
        switch = is_switch(name)
        if switch and not isinstance(value, bool):
            raise ValueError(f"{name}: use true or false, not {value!r}")
        if name in TEXT_PARAMS and not isinstance(value, str):
            raise ValueError(f"{name}: use one of its text values, not {value!r}")
        if not switch and name not in TEXT_PARAMS and (isinstance(value, bool) or not isinstance(value, (int, float))):
            raise ValueError(f"{name}: use a number, not {value!r}")


def _value(name, x):
    if name in MENUS:
        index = MENUS[name].index(x)
        return _bytes(4, _int(1, index * 2) if index else b"")
    if isinstance(x, str):
        return _bytes(5, x)
    if isinstance(x, bool) or name in INT_PARAMS:
        return _int(3, int(x))
    return _double(2, float(x))


def _resolution(w, h):
    return _bytes(3, _int(1, w), _int(2, h), _float(3, 1), _int(4, w), _int(5, h), _float(6, 1),
                  _int(7, w), _int(8, h), _int(9, 0xFFFFFFFF))


def _tail(ts, last):
    return _bytes(3, _int(4, 190), _int(5, 180), _int(7, 1), _int(8, last), _bytes(9), _bytes(10, _MARK), _int(12, ts))


def _clip_body(params, version_id, ts, w, h, label):
    entries = b"".join(_bytes(5, _bytes(1, k), _bytes(2, _value(k, params[k]))) for k in sorted(params))

    def tool(entry_id, payload):
        return _bytes(1, _int(1, entry_id), _bytes(2, payload))

    # The instance id must be "<context>_<clip version id>_<node id>". With any other form the node
    # appears, but the plugin quietly runs on its defaults.
    tools = _bytes(10, _MARK,
                   tool(0xC0000049, _bytes(5, PLUGIN_ID)),
                   tool(0xC000005E, _bytes(5, f"{CONTEXT}_{version_id}_2")),
                   tool(0xC0000063, _int(4, 0)),
                   tool(0xC0000087, _bytes(21, _int(1, 0x4F4659), _bytes(2, PLUGIN_ID), _bytes(3, CONTEXT), _int(4, 1), entries)),
                   tool(0xC00000D2, _int(4, 0)))
    node = _bytes(7, _int(1, 2), _int(2, 1), _int(4, 190), _int(5, 180), _bytes(6, label), _int(7, 1), _int(8, 44), tools, _int(12, ts))

    def port(field, a, b, c):
        return _bytes(field, _int(1, a), _int(2, b), _bytes(3, _int(1, c), _int(2, 64), _int(3, a), _int(4, 2)))

    return _bytes(1, _int(1, 2), _int(2, 1), _resolution(w, h), node, port(9, 8, 80, 24), port(10, 9, 64, 25),
                  _int(11, 1), _int(12, ts)) + _tail(ts, 84)


def _track_body(ts, w, h):
    return _bytes(1, _int(1, 0xFFFFFFFF), _int(2, 1), _resolution(w, h), _int(4, 310722),
                  _bytes(9, _int(1, 2), _int(2, 64)), _bytes(10, _int(1, 3), _int(2, 64)),
                  _int(11, 1), _int(12, ts)) + _tail(ts, 85)


def _version(version_id, kind, has_correction, body):
    tags = [("HasCorrection", has_correction), ("VerType", kind), ("ImplVersion", 1), ("IncludedInRecording", "true"),
            ("FlatPassEnabled", "false"), ("RGBAOutputEnabled", "false"),
            ("Body", "81" + _zstd_store(body).hex()), ("UseVersionClipProcParams", "true")]
    return (f'  <ListMgt::LmVersion DbId="{version_id}">\n   <FieldsBlob/>\n   <Name/>\n'
            + "".join(f"   <{k}>{v}</{k}>\n" for k, v in tags) + "  </ListMgt::LmVersion>\n")


def build(params, width=1920, height=1080, label="Dehancer"):
    """Return .drx text for one node. params: {control id: number | bool | str}. Unlisted controls keep their defaults."""
    check(params)
    vid, ts = str(uuid.uuid4()), int(time.time())
    head = [("SrcHint", "Timeline 1"), ("SrcType", 1), ("GalleryPath", ""), ("Label", "Dehancer"), ("RecTC", "01:00:00:00"),
            ("SrcTC", "00:00:00:00"), ("DpxDescriptor", 50), ("Width", width), ("Height", height), ("BitDepth", 10),
            ("PAR", 1), ("Endianship", 1), ("CreateTime", time.strftime("%Y-%m-%dT%H:%M:%S.000"))]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!--DbAppVer="19.1.3.0007" DbPrjVer="14"-->\n'
            f'<Gallery::GyStill DbId="{uuid.uuid4()}">\n <FieldsBlob/>\n'
            + "".join(f" <{k}>{v}</{k}>\n" for k, v in head)
            + " <pClipFullVer>\n" + _version(vid, 0, "true", _clip_body(params, vid, ts, width, height, label))
            + " </pClipFullVer>\n <pTrackVer>\n" + _version(str(uuid.uuid4()), 1, "false", _track_body(ts, width, height))
            + " </pTrackVer>\n <PrimaryCCMode>0</PrimaryCCMode>\n</Gallery::GyStill>\n")


# ---- reading ----------------------------------------------------------------------------------
def _fields(b):
    i = 0

    def varint():
        nonlocal i
        r = s = 0
        while True:
            c = b[i]
            r |= (c & 127) << s
            s += 7
            i += 1
            if c < 128:
                return r

    while i < len(b):
        tag = varint()
        field, wire = tag >> 3, tag & 7
        if wire == 0:
            yield field, varint()
        elif wire == 1:
            yield field, struct.unpack("<d", b[i:i + 8])[0]
            i += 8
        elif wire == 5:
            yield field, struct.unpack("<f", b[i:i + 4])[0]
            i += 4
        elif wire == 2:
            n = varint()
            yield field, b[i:i + n]
            i += n
        else:
            raise ValueError(f"unexpected wire type {wire}")


def _all(b, field):
    return [v for f, v in _fields(b) if f == field]


def read(drx_text):
    """Return [{"plugin", "node", "params"}] for each plugin found in a .drx.

    For Dehancer, the params can go straight back into build().
    """
    body = re.search(r"<pClipFullVer>.*?<Body>([0-9a-fA-F]+)</Body>", drx_text, re.S)
    if not body:
        raise ValueError("no clip grade found in this file")
    raw = bytes.fromhex(body[1])
    raw = _zstd_load(raw[1:]) if raw[0] == 0x81 else raw
    found = []
    for container in _all(raw, 1):
        for node in _all(container, 7):
            for tools in _all(node, 10):
                for entry in _all(tools, 1):
                    for wrapped in _all(entry, 2):
                        for ofx in _all(wrapped, 21):
                            params, plugin = {}, _all(ofx, 2)[0].decode()
                            for p in _all(ofx, 5):
                                name = _all(p, 1)[0].decode()
                                v = list(_fields(_all(p, 2)[0]))
                                kind, x = v[0] if v else (0, None)
                                if kind == 4:  # numbered menu, stored as a zigzag index
                                    n = (_all(x, 1) or [0])[0]
                                    n = n >> 1 ^ -(n & 1)
                                    menu = MENUS.get(name, []) if plugin == PLUGIN_ID else []
                                    x = menu[n] if 0 <= n < len(menu) else {"choice": n}
                                elif isinstance(x, bytes):
                                    x = x.decode("utf-8", "replace") if kind == 5 else x.hex()
                                elif plugin == PLUGIN_ID and is_switch(name):
                                    x = bool(x)
                                params[name] = x
                            found.append({"plugin": plugin, "node": _all(node, 1)[0], "params": params})
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build or read .drx grades holding a Dehancer node.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write a .drx from a look file")
    b.add_argument("look")
    b.add_argument("out")
    b.add_argument("--width", type=int, default=1920)
    b.add_argument("--height", type=int, default=1080)
    r = sub.add_parser("read", help="print the plugin settings inside a .drx")
    r.add_argument("drx")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        with open(a.look, encoding="utf-8") as f:
            look = json.load(f)
        text = build(look.get("params", look), a.width, a.height)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {a.out}")
    else:
        with open(a.drx, encoding="utf-8") as f:
            json.dump(read(f.read()), sys.stdout, indent=2)
        print()


if __name__ == "__main__":
    main()
