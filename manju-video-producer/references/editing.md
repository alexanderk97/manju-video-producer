# Edit, render and check

Build the edit from the accepted shot list and actual clip timestamps. Check trims frame by frame at the edit points. Keep frame size and frame rate consistent, avoiding unintended stretching or excess crops. Place dialogue or narration first, then ambient, effects and music. Balance the mix so speech stays clear. Build captions from the final dialogue timing with readable line breaks and safe margins. Use the episode’s title and credits only where the script or brief calls for them.

## DaVinci Resolve

Use the connected Resolve tools, starting with the installed API documentation. Create a new named project or use the episode project explicitly selected by the client. Set dimensions and fps before adding media. Import selected takes, append clips with source in/out and record frame positions, and check timeline item positions and duration against the edit. Add separate audio tracks where needed. Use Resolve's subtitle tools or import SRT through the UI if subtitle automation is missing. If neither path is available, prepare timed captioned footage locally and keep the clean sources and SRT in the handoff.

Use the render queue to export an H.264/AAC MP4 or the requested format. Poll the specific render job and verify the output path and actual media. Export the editable Resolve project when supported. A .drp references source media, so include the selected media and relink instructions, or use an archive if available and appropriate.

## 剪映 / CapCut

Verify the installed desktop product and its supported controls. When desktop control is available, create the project in the app, import clips and stems, assemble and trim in shot order, import the timed SRT where supported, review and export. Browser-only ChatGPT requires a connected service with access to the editor machine for these actions. Use controls exposed by the installed app. If editing access is unavailable, provide numbered source clips, the cut list with exact timecodes, dialogue/music/effects stems where used, SRT, and a locally rendered MP4 if a rendering tool is available. Call this an editor handoff and describe what remains necessary for an editable 剪映 project.

## Acceptance checks

Open the rendered file. Verify opening, final frame, cut order, expected aspect ratio and runtime, no offline clips or unintended black frames, no mistaken subtitle timing, readable Chinese characters, and audible speech. Spot-check continuity, mix and safe margins. Deliver only files actually built and verified. Link the MP4 and SRT and include the editable project or handoff files where applicable.

## Local rendering helper

When a fallback master or normalized clips for the editor are needed, install Python 3.9+, FFprobe and an FFmpeg build with H.264 (libx264) and AAC encoding. Use an FFmpeg build with libass and install Noto Sans CJK SC for visibly burned Chinese captions. A build without libass produces an MP4 with selectable captions and a separate clean MP4. Check actual CJK glyphs before delivery.

Write `edit.json` beside the shot files or their parent folder, then run `python3 scripts/assemble.py /path/to/episode/edit.json`. Use timeline-rate frames for each source trim after fps normalization. Shots are sequential. Supply an already mixed episode audio file if using separate dialogue, music, and effects. Otherwise the helper uses each source clip's audio.

```json
{
  "width": 1080,
  "height": 1920,
  "fps": 24,
  "subtitles": "captions.srt",
  "mix": "audio/final-mix.wav",
  "shots": [
    {"id": "S01-SH01", "path": "takes/S01-SH01.mp4", "in_frame": 12, "frames": 96},
    {"id": "S01-SH02", "path": "takes/S01-SH02.mp4", "in_frame": 6, "frames": 84}
  ]
}
```

Omit `mix` to retain source audio. Omit `subtitles` only for an episode that needs no captions or when captions will be added in the editor. Output is written to a new `delivery` folder, including ordered, trimmed clips and the frame-position manifest. With a mix, add the resulting mix file at the timeline origin. Add captions at the same origin. The local helper is a straight-cut renderer and prepares assets usable by either editor. Use the connected editor for project-specific transitions, subtitle styling and native project export.

For a straight-cut Resolve project, load the functions from `scripts/resolve_edit.py` in the connected Resolve Python scripting tool. Call `build(resolve, unique_project_name, width, height, fps, shots, mix)`, where `shots` contains absolute paths to the prepared clips paired with the corresponding frame counts. Pass the absolute prepared mix path or `None`. The build verifies every item placement. Add and check the SRT subtitle track before calling `render(project, output_dir, unique_filename, burn_captions=True)`. Use a unique filename in an existing output folder. Wait for that specific job to succeed and verify the file. For a clean master call render with captions disabled.
