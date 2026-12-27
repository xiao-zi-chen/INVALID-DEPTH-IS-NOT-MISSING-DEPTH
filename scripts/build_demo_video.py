"""Build the polished 37.5-second ProxFill case video.

This stable entry point delegates to the versioned renderer so README commands
remain valid while the visual treatment can evolve independently.
"""
from pathlib import Path
import runpy

renderer = Path(__file__).with_name("build_case_video_v2.py")
runpy.run_path(str(renderer), run_name="__main__")
