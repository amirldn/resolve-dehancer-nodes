#!/usr/bin/env python3
"""Put a Dehancer look on clips in the open DaVinci Resolve timeline, as a real Color page node.

From a terminal (Resolve Studio open, external scripting set to Local):
    python3 apply_look.py look.json [--timeline NAME] [--track 1] [--clips 1,2,5] [--replace]

From a script that already has `resolve`:
    apply(resolve, params, overrides={3: {"inputTemperature": -10}})

Applying a .drx replaces a clip's whole node tree. So unless --replace is given, each clip first gets
a new local version called "Dehancer", and the earlier grade stays available under its old version.
"""
import argparse, json, os, sys, tempfile

try:
    import dehancer_drx
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import dehancer_drx


def connect():
    try:
        import DaVinciResolveScript as dvr
    except ImportError:
        for p in ("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules",
                  os.path.join(os.environ.get("PROGRAMDATA", ""), "Blackmagic Design", "DaVinci Resolve", "Support", "Developer", "Scripting", "Modules"),
                  "/opt/resolve/Developer/Scripting/Modules"):
            sys.path.append(p)
        import DaVinciResolveScript as dvr
    r = dvr.scriptapp("Resolve")
    if not r:
        raise SystemExit("Could not reach Resolve. Open it, and set Preferences > System > General > External scripting using: Local.")
    return r


def find_timeline(project, name=None):
    if not name:
        return project.GetCurrentTimeline()
    for i in range(1, project.GetTimelineCount() + 1):
        t = project.GetTimelineByIndex(i)
        if t.GetName() == name:
            return t
    raise SystemExit(f"No timeline called {name!r}")


def free_version_name(item, base="Dehancer"):
    names, n, name = set(item.GetVersionNameList(0) or []), 2, base
    while name in names:
        name, n = f"{base} {n}", n + 1
    return name


def apply(resolve, params, timeline=None, track=1, clips=None, overrides=None, replace=False):
    """Apply params to clips (1-based numbers; all if None). overrides: {clip number: params}. Returns one record per clip."""
    project = resolve.GetProjectManager().GetCurrentProject()
    tl = find_timeline(project, timeline) if project else None
    if not tl:
        raise SystemExit("No timeline is open. Open a project and a timeline in Resolve first.")
    w, h = int(tl.GetSetting("timelineResolutionWidth")), int(tl.GetSetting("timelineResolutionHeight"))
    overrides, report = overrides or {}, []
    for extra in [{}, *overrides.values()]:  # catch a bad value before any clip is touched
        dehancer_drx.check({**params, **extra})
    with tempfile.TemporaryDirectory() as tmp:
        for n, item in enumerate(tl.GetItemListInTrack("video", track) or [], 1):
            if clips and n not in clips:
                continue
            path = os.path.join(tmp, f"{n}.drx")
            with open(path, "w", encoding="utf-8") as f:
                f.write(dehancer_drx.build({**params, **overrides.get(n, {})}, w, h))
            version, before = None, item.GetCurrentVersion()
            if not replace:
                version = free_version_name(item)
                if not item.AddVersion(version, 0):
                    report.append({"clip": n, "name": item.GetName(), "ok": False, "error": "could not add a version, so the clip was left alone"})
                    continue
            graph = item.GetNodeGraph()
            applied = bool(graph and graph.ApplyGradeFromDRX(path, 0))
            tools = (graph.GetToolsInNode(1) or []) if applied else []
            ok = any("Dehancer" in t for t in tools)  # Resolve can return True for a grade it didn't load
            if not ok and version:  # leave the clip as it was found
                item.LoadVersionByName(before["versionName"], before["versionType"])
                item.DeleteVersionByName(version, 0)
                version = None
            report.append({"clip": n, "name": item.GetName(), "version": version, "tools": tools, "ok": ok})
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Apply a Dehancer look to a Resolve timeline.")
    ap.add_argument("look")
    ap.add_argument("--timeline")
    ap.add_argument("--track", type=int, default=1)
    ap.add_argument("--clips", help="clip numbers, such as 1,2,5")
    ap.add_argument("--replace", action="store_true", help="overwrite the current grade instead of adding a version")
    a = ap.parse_args(argv)
    with open(a.look, encoding="utf-8") as f:
        look = json.load(f)
    clips = {int(x) for x in a.clips.split(",")} if a.clips else None
    overrides = {int(k): v for k, v in look.get("clips", {}).items()}
    report = apply(connect(), look.get("params", look), a.timeline, a.track, clips, overrides, a.replace)
    print(json.dumps(report, indent=2))
    return 0 if report and all(r["ok"] for r in report) else 1


if __name__ == "__main__":
    sys.exit(main())
