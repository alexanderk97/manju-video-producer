"""Helpers for the Resolve Python environment or its connected scripting tool."""


def ensure(value, message):
    if not value:
        raise RuntimeError(message)
    return value


def build(resolve, name, width, height, fps, shots, mix=None):
    """Create a new project from ordered, trimmed local clips at the timeline fps."""
    manager = resolve.GetProjectManager()
    project = ensure(manager.CreateProject(name), f"Could not create a new project: {name}")
    for key, value in (
        ("timelineFrameRate", fps),
        ("timelineResolutionWidth", width),
        ("timelineResolutionHeight", height),
    ):
        ensure(project.SetSetting(key, str(value)), f"Resolve rejected setting {key}={value}.")

    pool = project.GetMediaPool()
    timeline = ensure(pool.CreateEmptyTimeline(name), "Could not create timeline.")
    ensure(project.SetCurrentTimeline(timeline), "Could not activate timeline.")
    ensure(timeline.SetStartTimecode("00:00:00:00"), "Could not set timeline start.")
    origin = timeline.GetStartFrame()
    position = 0
    for path, frames in shots:
        imported = pool.ImportMedia([path])
        ensure(len(imported or []) == 1, f"Could not import shot: {path}")
        clip = {"mediaPoolItem": imported[0], "recordFrame": origin + position}
        if mix:
            clip["mediaType"] = 1
        placed = pool.AppendToTimeline([clip])
        ensure(len(placed or []) == 1, f"Could not place shot: {path}")
        ensure(placed[0].GetStart() == origin + position
               and placed[0].GetDuration() == frames, f"Unexpected timeline trim: {path}")
        position += frames

    if mix:
        if timeline.GetTrackCount("audio") == 0:
            ensure(timeline.AddTrack("audio", "stereo"), "Could not add stereo track.")
        imported = pool.ImportMedia([mix])
        ensure(len(imported or []) == 1, f"Could not import mix: {mix}")
        placed = pool.AppendToTimeline([{
            "mediaPoolItem": imported[0], "recordFrame": origin,
            "trackIndex": 1, "mediaType": 2,
        }])
        ensure(len(placed or []) == 1 and placed[0].GetStart() == origin
               and placed[0].GetDuration() == position, "Mix and cut have different timing.")
    ensure(manager.SaveProject(), "Could not save Resolve project.")
    return project


def render(project, directory, filename, burn_captions=False):
    """Queue a single MP4 render. Wait for this job ID and validate the output."""
    codecs = project.GetRenderCodecs("mp4")
    codec = next((value for label, value in (codecs or {}).items()
                  if "h264" in label.lower().replace(".", "").replace(" ", "")), None)
    ensure(codec, "This Resolve installation has no H.264 MP4 render codec.")
    ensure(project.SetCurrentRenderFormatAndCodec("mp4", codec), "Could not select MP4/H.264.")
    ensure(project.SetCurrentRenderMode(1), "Could not select single clip mode.")
    settings = {
        "TargetDir": directory, "CustomName": filename, "SelectAllFrames": True,
        "ExportVideo": True, "ExportAudio": True, "AudioCodec": "aac",
        "ExportSubtitle": burn_captions,
    }
    if burn_captions:
        settings["SubtitleFormat"] = "BurnIn"
    ensure(project.SetRenderSettings(settings), "Resolve rejected the render settings.")
    job_id = ensure(project.AddRenderJob(), "Could not add render job.")
    ensure(project.StartRendering([job_id]), f"Could not start render job {job_id}.")
    return job_id
