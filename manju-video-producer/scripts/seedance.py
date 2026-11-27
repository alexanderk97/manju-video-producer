#!/usr/bin/env python3
"""Preview and execute an approved Ark Seedance 2.5 image-to-video batch."""

import argparse
import base64
import hashlib
import json
import mimetypes
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TASKS_URL = "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks"
TERMINAL_ERRORS = {"failed", "cancelled", "expired"}
ACTIVE = {"queued", "running"}
MIME_TYPES = {"image/png", "image/jpeg", "image/webp"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(
        data, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def image_path(root, filename):
    path = (root / filename).resolve()
    require(root in path.parents and path.is_file(), f"Missing or outside episode: {filename}")
    require(path.stat().st_size < 30_000_000, f"Reference is too large: {filename}")
    mime = mimetypes.guess_type(path.name)[0]
    require(mime in MIME_TYPES, f"Expected a PNG, JPEG or WebP file: {filename}")
    return path, mime


def load_batch(path):
    batch = json.loads(path.read_text(encoding="utf-8"))
    model = batch["model"]
    require(
        re.fullmatch(r"doubao-seedance-2-5(?:-flash)?-\d{6}|ep-[A-Za-z0-9-]+", model),
        "Use a Seedance 2.5 model ID or a verified 2.5 endpoint ID.",
    )
    require(batch["ratio"] in {"9:16", "16:9", "1:1", "4:3", "3:4", "21:9", "adaptive"},
            "Unsupported ratio.")
    require(batch["resolution"] in {"480p", "720p", "1080p", "4k"}, "Unsupported resolution.")
    if "-flash-" in model:
        require(batch["resolution"] in {"480p", "720p"}, "Flash supports 480p or 720p.")
    require(type(batch["generate_audio"]) is bool, "generate_audio must be true or false.")
    require(isinstance(batch["shots"], list) and batch["shots"], "At least one shot is required.")
    seen = set()
    image_hashes = {}
    for shot in batch["shots"]:
        name = shot["id"]
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name)
                and name.lower() not in seen, f"Invalid or duplicate shot ID: {name}")
        seen.add(name.lower())
        require(type(shot["duration"]) is int and 4 <= shot["duration"] <= 30,
                f"{name}: choose a duration between 4 and 30 seconds.")
        require(isinstance(shot["prompt"], str) and shot["prompt"].strip(),
                f"{name}: missing prompt.")
        images = shot.get("images", [])
        roles = [item["role"] for item in images]
        limit = 10 if "-flash-" in model else 30
        require(
            not roles or roles in (["first_frame"], ["first_frame", "last_frame"])
            or (set(roles) == {"reference_image"} and len(roles) <= limit),
            f"{name}: choose either frame mode or ordered reference-image mode.",
        )
        body_size = len(encode(shot["prompt"])) + 4096
        for item in images:
            ref, _ = image_path(path.parent, item["path"])
            body_size += ((ref.stat().st_size + 2) // 3) * 4 + 128
            if item["path"] not in image_hashes:
                image_hashes[item["path"]] = hashlib.sha256(ref.read_bytes()).hexdigest()
        require(body_size < 64_000_000, f"{name}: request exceeds allowed size.")
    revision = hashlib.sha256(encode({"batch": batch, "images": image_hashes,
                                     "endpoint": TASKS_URL})).hexdigest()
    return batch, image_hashes, revision


def shot_payload(batch, shot, root, hashes):
    content = [{"type": "text", "text": shot["prompt"]}]
    for item in shot.get("images", []):
        path, mime = image_path(root, item["path"])
        data = path.read_bytes()
        require(hashlib.sha256(data).hexdigest() == hashes[item["path"]],
                f"Reference changed after preview: {item['path']}")
        uri = f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
        content.append({"type": "image_url", "image_url": {"url": uri}, "role": item["role"]})
    keys = ("model", "ratio", "resolution", "generate_audio")
    payload = {**{key: batch[key] for key in keys}, "duration": shot["duration"],
               "content": content, "watermark": False}
    if any(item.get("role") == "reference_image" for item in content):
        payload["omni_reference_task_type"] = "reference"
    return payload


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api(key, task_id=None, payload=None):
    suffix = "/" + urllib.parse.quote(task_id, safe="") if task_id else ""
    request = urllib.request.Request(
        TASKS_URL + suffix, data=encode(payload) if payload is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=90) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Ark returned HTTP {error.code}. Check the Ark console.") from None
    except urllib.error.URLError:
        raise RuntimeError("Could not reach Ark. Check network and task status.") from None


def atomic_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_bytes(encode(data) + b"\n")
    temp.replace(path)


def download(url, output):
    require(urllib.parse.urlsplit(url).scheme == "https", "Expected an HTTPS output URL.")
    partial = output.with_suffix(".part")
    try:
        with urllib.request.urlopen(url, timeout=90) as response, partial.open("wb") as file:
            require(urllib.parse.urlsplit(response.geturl()).scheme == "https",
                    "Expected an HTTPS download.")
            require(response.headers.get_content_type() in
                    {"video/mp4", "video/quicktime", "application/octet-stream"},
                    "Expected a video download.")
            shutil.copyfileobj(response, file)
        require(partial.stat().st_size > 0, "Provider returned an empty download.")
        partial.replace(output)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise


def execute_batch(path, batch, hashes, revision, key, poll_seconds, timeout):
    folder = path.parent / "seedance" / revision
    folder.mkdir(parents=True, exist_ok=True)
    lock = folder / "run.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise RuntimeError("A runner holds this batch lock. If it stopped unexpectedly, "
                           "verify it is inactive before removing the empty run.lock directory.")
    try:
        run_locked(path, batch, hashes, folder, key, poll_seconds, timeout)
    finally:
        lock.rmdir()


def run_locked(path, batch, hashes, folder, key, poll_seconds, timeout):
    journal = folder / "journal.json"
    state = json.loads(journal.read_text()) if journal.exists() else {}
    if any(entry["status"] == "submitting" for entry in state.values()):
        raise RuntimeError(f"Uncertain submission. Reconcile task ID in {journal}.")
    for shot in batch["shots"]:
        name = shot["id"]
        if name in state:
            continue
        payload = shot_payload(batch, shot, path.parent, hashes)
        state[name] = {"status": "submitting"}
        atomic_json(journal, state)
        task_id = api(key, payload=payload)["id"]
        require(isinstance(task_id, str) and task_id, "Ark did not return a task ID.")
        state[name] = {"status": "queued", "task_id": task_id}
        atomic_json(journal, state)
        print(f"{name}: submitted {task_id}", flush=True)

    deadline = time.monotonic() + timeout
    while True:
        pending = []
        for name, entry in state.items():
            if entry["status"] in TERMINAL_ERRORS:
                continue
            if entry["status"] == "downloaded":
                output = folder / entry["file"]
                if output.is_file() and output.stat().st_size > 0:
                    continue
            task = api(key, task_id=entry["task_id"])
            status = task["status"]
            if status == "succeeded":
                container = task.get("output_format") or "mp4"
                require(container in {"mp4", "mov"}, f"Unexpected container: {container}")
                output = folder / f"{name}.{container}"
                download(task["content"]["video_url"], output)
                entry.update(status="downloaded", file=output.name)
                print(f"{name}: downloaded {output}", flush=True)
            elif status in TERMINAL_ERRORS:
                entry.update(status=status, error_code=(task.get("error") or {}).get("code"))
                print(f"{name}: {status}", flush=True)
            else:
                require(status in ACTIVE, f"Unknown provider status for {name}: {status}")
                entry["status"] = status
                pending.append(name)
            atomic_json(journal, state)
        if not pending:
            break
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError(f"Polling paused for {', '.join(pending)}. Run again to resume.")
        time.sleep(min(poll_seconds, remaining))
    incomplete = [name for name, entry in state.items() if entry["status"] != "downloaded"]
    require(not incomplete, f"These shots need review: {', '.join(incomplete)}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["preview", "run"])
    parser.add_argument("batch", type=Path)
    parser.add_argument("--approved")
    parser.add_argument("--poll-seconds", type=int, default=15)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    path = args.batch.resolve()
    batch, hashes, revision = load_batch(path)
    if args.command == "preview":
        summary = {
            "provider": "Volcengine Ark Beijing",
            "revision": revision,
            "clip_count": len(batch["shots"]),
            "generated_seconds": sum(shot["duration"] for shot in batch["shots"]),
            "batch": batch,
            "reference_sha256": hashes,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return
    require(args.approved == revision, f"Approval must match current batch revision: {revision}")
    require(args.poll_seconds > 0 and args.timeout > 0, "Polling intervals must be positive.")
    key = os.environ.get("ARK_API_KEY")
    require(key, "ARK_API_KEY is missing in the local runtime.")
    execute_batch(path, batch, hashes, revision, key, args.poll_seconds, args.timeout)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError) as error:
        print(f"Seedance: {error}", file=sys.stderr)
        sys.exit(1)
