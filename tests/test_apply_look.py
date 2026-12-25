import pathlib, sys, unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import apply_look


def clip(works=True, tools=("OFX: Dehancer Pro 7.0.1",)):
    c = mock.Mock()
    c.GetVersionNameList.return_value = ["Version 1", "Dehancer"]
    c.GetCurrentVersion.return_value = {"versionName": "Version 1", "versionType": 0}
    c.GetNodeGraph.return_value.ApplyGradeFromDRX.return_value = works
    c.GetNodeGraph.return_value.GetToolsInNode.return_value = list(tools)
    return c


def resolve(*clips):
    r = mock.Mock()
    tl = r.GetProjectManager().GetCurrentProject().GetCurrentTimeline()
    tl.GetSetting.return_value = "1080"
    tl.GetItemListInTrack.return_value = list(clips)
    return r


class ApplyTests(unittest.TestCase):
    def test_adds_a_version_with_a_free_name(self):
        c = clip()
        self.assertTrue(apply_look.apply(resolve(c), {"grainAmount": 5})[0]["ok"])
        c.AddVersion.assert_called_once_with("Dehancer 2", 0)

    def test_replace_adds_no_version(self):
        c = clip()
        apply_look.apply(resolve(c), {}, replace=True)
        c.AddVersion.assert_not_called()

    def test_failure_puts_the_old_version_back(self):
        for c in (clip(works=False), clip(tools=())):  # refused, or accepted without loading anything
            self.assertFalse(apply_look.apply(resolve(c), {})[0]["ok"])
            c.LoadVersionByName.assert_called_once_with("Version 1", 0)
            c.DeleteVersionByName.assert_called_once_with("Dehancer 2", 0)

    def test_bad_value_stops_before_any_clip_changes(self):
        c = clip()
        with self.assertRaises(ValueError):
            apply_look.apply(resolve(c, clip()), {}, overrides={2: {"halationEnabled": 1}})
        c.AddVersion.assert_not_called()


if __name__ == "__main__":
    unittest.main()
