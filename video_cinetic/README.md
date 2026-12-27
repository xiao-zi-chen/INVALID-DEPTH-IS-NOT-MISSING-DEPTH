# ProxFill Cinetic launch film

This folder contains the editable source and the verified export for the ProxFill project video.

## Contents

- `src/build_cinetic_video.py` renders the film from the real ProxFill release assets.
- `out/proxfill-cinetic-demo.mp4` is the 28-second 1920x1080 H.264/AAC master.
- `out/proxfill-cinetic-poster.png` is the still used by the project pages.
- `out/proxfill-cinetic.vtt` provides the timed transcript for web players.
- `TREATMENT.md` records the Cinetic-style story, timing and evidence choices.
- `review_cinetic/` contains the automated render report and contact sheets.

## Rebuild

From the repository root, run

```powershell
python video_cinetic/src/build_cinetic_video.py
```

The script reads only the checked-in figures in `docs/assets/`. The short audio bed is generated procedurally in the script, so the package does not depend on a third-party recording.

## Verification

The delivered export was checked with the Cinetic review script for cadence, frame count, dimensions, progressive H.264, Rec.709 tags, stereo AAC at 48 kHz and stream alignment.
