"""Greybox Lab automation hook (installed by tools/greybox/run_ue_build.py).
Does nothing in a normal editor session: it only acts when GB_BOOT names a boot script,
which run_ue_build.py sets for the editor it launches."""
import os
import runpy

_boot = os.environ.get("GB_BOOT")
if _boot and os.path.exists(_boot):
    runpy.run_path(_boot, run_name="__main__")
