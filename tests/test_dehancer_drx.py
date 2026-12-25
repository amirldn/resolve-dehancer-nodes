import json, pathlib, sys, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import dehancer_drx as d


class DrxTests(unittest.TestCase):
    def setUp(self):
        # A frame of stored blocks needs no zstd library: drop the 9-byte header, then each 3-byte block header.
        def unpack(b):
            out, i = b"", 9
            while True:
                h = int.from_bytes(b[i:i + 3], "little")
                out += b[i + 3:i + 3 + (h >> 3)]
                i += 3 + (h >> 3)
                if h & 1:
                    return out
        self.unpack = unpack
        p = mock.patch.object(d, "_zstd_load", unpack)
        p.start()
        self.addCleanup(p.stop)

    def test_settings_survive_a_round_trip(self):
        look = json.loads((ROOT / "looks" / "warm-nostalgic.json").read_text())["params"]
        got = d.read(d.build(look))
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["plugin"], d.PLUGIN_ID)
        self.assertEqual(got[0]["params"], look)

    def test_instance_id_is_tied_to_the_clip_version(self):
        text = d.build({"halationEnabled": True})
        vid = text.split('<pClipFullVer>')[1].split('DbId="')[1].split('"')[0]
        body = bytes.fromhex(text.split("<Body>")[1].split("</Body>")[0])
        self.assertIn(f"{d.CONTEXT}_{vid}_2".encode(), self.unpack(body[1:]))

    def test_wrong_dropdown_value_is_refused(self):
        with self.assertRaises(ValueError):
            d.build({"printProfileList": "kodak-2383"})

    def test_film_gate_and_menus_survive_a_round_trip(self):
        for menu in ("Negative", "Positive", "OFF"):
            look = {"overscanEnabled": True, "overscanGateSelector": "film_gates_super_8mm_133", "overscanPerforationType": menu}
            got = d.read(d.build(look))[0]["params"]
            self.assertEqual(got, look)
            self.assertIs(got["overscanEnabled"], True)

    def test_menu_is_stored_by_position(self):
        # The bytes Resolve uses: field 4, holding a zigzag index that is left out when it is 0.
        self.assertEqual(d._value("overscanPerforationType", "OFF"), bytes.fromhex("22020804"))
        self.assertEqual(d._value("overscanPerforationType", "Negative"), bytes.fromhex("2200"))

    def test_menu_refuses_a_number(self):
        with self.assertRaises(ValueError):
            d.build({"colorMode": 1})

    def test_stored_frame_handles_more_than_one_block(self):
        data = bytes(range(256)) * 1200
        self.assertEqual(self.unpack(d._zstd_store(data)), data)

    def test_stored_frame_is_valid_zstd(self):
        try:
            import zstandard
        except ImportError:
            self.skipTest("zstandard is not installed")
        data = bytes(range(256)) * 1200
        self.assertEqual(zstandard.ZstdDecompressor().decompress(d._zstd_store(data)), data)


if __name__ == "__main__":
    unittest.main()
