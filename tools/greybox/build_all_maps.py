"""Build every floor-plan map into its own UE5 level and export a top-down capture.

Normally started for you by tools/greybox/run_ue_build.py (fully automated, from a terminal).
It also works by hand, inside Unreal Editor (Output Log, Cmd mode):
    py "D:/Valorant maps greybox/tools/greybox/build_all_maps.py"
    py "D:/Valorant maps greybox/tools/greybox/build_all_maps.py" 03_observatory 07_cistern   # just these
    py "D:/Valorant maps greybox/tools/greybox/build_all_maps.py" --capture-only               # re-export PNGs

Flags:
    --capture-only     skip building; just open each level and re-export ue_topdown.png
    --wait=SECONDS     pause between building and capturing, so shaders can compile (default 20)
    --report=PATH      write a JSON report of what happened (used by run_ue_build.py)
    --quit             close the editor when finished (used by run_ue_build.py)
    --reel=DIR         with --3d: also render each map's showreel frames into DIR/<id>/ (see build_3d.Reel)
    --reel-only        with --reel: skip the still captures
    --3d               build the lit, walkable 3D versions instead (build_3d.py): levels
                       /Game/Maps/L_<id>_3D, captures renders/ue_3d_hero.png + ue_3d_top.png.
                       The floor-plan levels L_<id> are not touched.

For each maps/NN_slug/spec.json that has a "camera" block (compiled by mapgen.py):
  1. open /Game/Maps/L_<id>, or create it as an empty level,
  2. build the static greyscale floor plan (build_greybox.build),
  3. save the level,
  4. after the shader wait, reopen each level and export maps/<id>/renders/ue_topdown.png.

The work runs one step per editor tick, so the editor keeps drawing (and compiling shaders)
while it goes. Save any unsaved work first: this script switches levels.
"""
import glob
import importlib.util
import json
import os
import sys
import time

import unreal

REPO_ROOT_FALLBACK = r"D:\Valorant maps greybox"
START_DELAY_S = 3.0
SHOOT_AFTER_FRAMES = 5       # frames to wait after opening a level before capturing


def repo_root():
    try:
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    except NameError:
        return REPO_ROOT_FALLBACK


def log(msg):
    unreal.log(f"[greybox] {msg}")


def err(msg):
    unreal.log_error(f"[greybox] {msg}")


def load_builder(root, name="build_greybox"):
    """build_greybox (floor plans) or build_3d (lit, walkable 3D levels)."""
    sys._gb_no_autorun = True          # stop the builder from running main() on import
    try:
        for stale in ("build_greybox", "build_3d"):   # pick up edits made since the last run
            sys.modules.pop(stale, None)
        path = os.path.join(root, "tools", "greybox", f"{name}.py")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys._gb_no_autorun = False


def parse_flags(argv):
    opts = {"only": set(), "capture_only": False, "wait": 20.0, "report": None, "quit": False,
            "3d": False, "reel": None, "reel_only": False}
    for a in argv:
        if a == "--3d":
            opts["3d"] = True
        elif a.startswith("--reel="):              # 3D only: render showreel frames into DIR/<id>/
            opts["reel"] = a.split("=", 1)[1]
        elif a == "--capture-only":
            opts["capture_only"] = True
        elif a == "--reel-only":                   # with --reel: skip the still captures
            opts["reel_only"] = True
        elif a == "--quit":
            opts["quit"] = True
        elif a.startswith("--wait="):
            opts["wait"] = float(a.split("=", 1)[1])
        elif a.startswith("--report="):
            opts["report"] = a.split("=", 1)[1]
        elif not a.startswith("-"):
            opts["only"].add(a)
    return opts


def find_jobs(root, only, three_d=False):
    jobs = []
    for spec_path in sorted(glob.glob(os.path.join(root, "maps", "[0-9][0-9]_*", "spec.json"))):
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        if "camera" not in spec or (only and spec["id"] not in only):
            continue
        jobs.append({"id": spec["id"], "spec_path": spec_path, "spec": spec,
                     "level": f"/Game/Maps/L_{spec['id']}" + ("_3D" if three_d else "")})
    return jobs


def open_or_create_level(asset_path):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        ok = les.load_level(asset_path)
    else:
        ok = les.new_level(asset_path)
    if not ok:
        raise RuntimeError(f"could not open or create {asset_path}")


class Runner:
    """One step per editor tick: start -> build (one map per tick) -> settle -> capture -> done."""

    def __init__(self, gb, jobs, opts):
        self.gb, self.jobs, self.opts = gb, jobs, opts
        self.phase = "start"
        self.t = 0.0
        self.i = 0
        self.frames = 0
        self.handle = None
        self.busy = False
        self.results = {j["id"]: {"level": j["level"], "built": False, "captured": False,
                                  "png": None, "errors": []} for j in jobs}
        self.started = time.time()

    def begin(self):
        old = getattr(sys, "_gb_runner_handle", None)
        if old is not None:                      # a previous run in this editor session
            try:
                unreal.unregister_slate_post_tick_callback(old)
            except Exception:
                pass
        self.handle = unreal.register_slate_post_tick_callback(self.tick)
        sys._gb_runner_handle = self.handle
        log(f"build_all: {len(self.jobs)} map(s){' (3D)' if self.opts['3d'] else ''}, "
            f"{'capture only' if self.opts['capture_only'] else 'build + capture'}, "
            f"shader wait {self.opts['wait']:.0f} s")

    def fail(self, job, msg):
        self.results[job["id"]]["errors"].append(msg)
        err(f"{job['id']}: {msg}")

    def tick(self, dt):
        # Opening, creating and saving levels pump Slate, which fires this callback again from
        # inside the running step. Without this guard the next map starts on top of the current
        # one (seen in the first automated run: maps 02-04 started inside map 01's new_level,
        # then the editor crashed).
        if self.busy:
            return
        self.busy = True
        try:
            self.step(dt)
        except Exception as e:                   # never leave a callback that throws every frame
            err(f"runner crashed in phase {self.phase}: {e}")
            self.finish()
        finally:
            self.busy = False

    def step(self, dt):
        self.t += dt
        if self.phase == "start":
            ar = unreal.AssetRegistryHelpers.get_asset_registry()
            if self.t >= START_DELAY_S and not ar.is_loading_assets():
                self.phase, self.i, self.t = ("settle" if self.opts["capture_only"] else "build"), 0, 0.0
            return

        if self.phase == "build":
            if self.i >= len(self.jobs):
                self.phase, self.t = "settle", 0.0
                log(f"build_all: all built; waiting {self.opts['wait']:.0f} s for shaders")
                return
            job = self.jobs[self.i]
            self.i += 1
            try:
                open_or_create_level(job["level"])
                self.gb.build(job["spec_path"], capture=False)
                if hasattr(self.gb, "probe_geometry"):          # 3D: trace the built heights
                    pr = self.gb.probe_geometry(job["spec"])
                    self.results[job["id"]]["probes"] = {k: pr[k] for k in ("n", "bad", "by_type", "worst")}
                    if pr["bad"]:
                        self.fail(job, f"{pr['bad']}/{pr['n']} height probes off the spec")
                unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
                self.results[job["id"]]["built"] = True
                log(f"{job['id']}: built and saved ({self.i}/{len(self.jobs)})")
            except Exception as e:
                self.fail(job, f"build failed: {e}")
            return

        if self.phase == "settle":
            wait = self.opts["wait"] if not self.opts["capture_only"] else min(self.opts["wait"], 5.0)
            if self.t >= wait:
                self.phase, self.i = "load", 0
            return

        if self.phase == "load":
            if self.i >= len(self.jobs):
                self.phase = "done"
                return
            job = self.jobs[self.i]
            try:
                open_or_create_level(job["level"])
                self.phase, self.frames = "shoot", 0
            except Exception as e:
                self.fail(job, f"open for capture failed: {e}")
                self.i += 1
            return

        if self.phase == "shoot":
            self.frames += 1
            if self.frames < SHOOT_AFTER_FRAMES:
                return
            job = self.jobs[self.i]
            self.i += 1
            if not self.opts.get("reel_only"):
                png = self.gb.capture_png(job["spec"], job["spec_path"])
                if png:
                    self.results[job["id"]].update(captured=True, png=png)
                else:
                    self.fail(job, "capture failed (see warnings above)")
            if self.opts["reel"] and hasattr(self.gb, "Reel"):
                try:
                    self.reel = self.gb.Reel(job["spec"], os.path.join(self.opts["reel"], job["id"]))
                    self.phase = "reel"
                except Exception as e:
                    self.fail(job, f"showreel setup failed: {e}")
                    self.phase = "load"
                return
            self.phase = "load"
            return

        if self.phase == "reel":
            job = self.jobs[self.i - 1]
            try:
                if self.reel.step(4):
                    self.results[job["id"]]["reel"] = len(self.reel.frames)
                    self.reel = None
                    self.phase = "load"
            except Exception as e:
                self.fail(job, f"showreel failed at frame {self.reel.i}: {e}")
                self.reel = None
                self.phase = "load"
            return

        if self.phase == "done":
            self.finish()

    def finish(self):
        if self.handle is not None:
            try:
                unreal.unregister_slate_post_tick_callback(self.handle)
            except Exception:
                pass
            self.handle = None
            sys._gb_runner_handle = None
        ok = [k for k, r in self.results.items() if not r["errors"]]
        bad = [k for k, r in self.results.items() if r["errors"]]
        log(f"build_all: {len(ok)} ok, {len(bad)} failed" + (f" ({', '.join(bad)})" if bad else "")
            + f" in {time.time() - self.started:.0f} s")
        if self.opts["report"]:
            try:
                with open(self.opts["report"], "w", encoding="utf-8") as f:
                    json.dump({"finished": time.time(), "capture_only": self.opts["capture_only"],
                               "maps": self.results}, f, indent=2)
            except Exception as e:
                err(f"could not write report: {e}")
        if self.opts["quit"]:
            log("build_all: quitting editor")
            unreal.SystemLibrary.quit_editor()


def main():
    root = repo_root()
    opts = parse_flags(sys.argv[1:])
    jobs = find_jobs(root, opts["only"], opts["3d"])
    if not jobs:
        err("no floor-plan specs matched; nothing to do")
        if opts["report"]:
            with open(opts["report"], "w", encoding="utf-8") as f:
                json.dump({"finished": time.time(), "maps": {}}, f)
        if opts["quit"]:
            unreal.SystemLibrary.quit_editor()
        return
    runner = Runner(load_builder(root, "build_3d" if opts["3d"] else "build_greybox"), jobs, opts)
    sys._gb_runner = runner                      # keep it alive after this script returns
    runner.begin()


main()
