---
name: manju-video-producer
description: Produce a 漫剧 or dynamic comic video from a script. Let the user choose the visual style, create multiview character, prop and location art, storyboard scenes, prepare Seedance 2.5 prompts, submit approved shots through Volcengine Ark or a connected Jimeng API, then edit and deliver a captioned episode through DaVinci Resolve or 剪映.
---

# 漫剧制作

When the user pastes a script, begin production. Use the script's language for dialogue, captions and prompts unless requested otherwise. Reply in the user's language. Default to a vertical 9:16 short, 24 fps, with a 1080×1920 delivery target. Derive runtime from beats and a timed reading. Preserve dialogue, plot, character identities and ending. State creative and technical assumptions in the review. Ask only for decisions that materially change the episode or block a selected service.

## 1. Choose the visual style and build the episode

Use an explicit style, selected preset or user-supplied reference immediately. When the user leaves the look open, present a compact style menu in their language before generating images. Offer a recommended preset based on the script and a custom or reference-image option. The user can choose a number, combine looks, describe a look, upload references, or delegate the decision. You can break down the script while the selection is pending. See the [style menu and visual brief](references/creative.md#visual-style-selection).

Save the selected look in the production bible and carry it through all character views, props, sets, storyboard frames and Seedance prompts. Show the selected look in the review. If it changes after assets exist, update the affected images and prompts and present the revised batch for approval before any paid regeneration.

Create one writable episode folder. Save the source, production bible, contact sheet, shot list and prompts there. Assign stable IDs to characters, costume variants, sets, scene states, props and shots. See [creative workflow](references/creative.md).

Use available image generation to create actual canonical images, then derive matched front, three-quarter, profile and back turnarounds and separate crops usable as video references. Make location establishing views, reverse angles and required story-state variations. Generate scene composition or framing references where needed. Inspect identity, wardrobe, scale, set geography and lighting across the result. Keep shot-ready reference images separate from contact sheets. If image generation is unavailable, provide the planned assets with their status and resume when an image tool or the actual images are available.

## 2. Review and approve

Create one motion prompt per shot or coherent sequence, including timed action, asset bindings, first and last beats, framing, camera motion, and audio direction. Keep the intended edit duration separate from the generated duration. Read [generation setup](references/generation.md) to match the selected provider and check account access, input modes and billing.

Present the asset contact sheet, scene beats, individual Seedance prompts, settings, per-shot generated seconds, total clips/seconds, and confirmed pricing or a clearly labeled estimate if available. Name the exact provider. Check that the selected editor or approved handoff route is available before incurring generation charges. Flag any unfinished or unavailable stage. For Ark, run the offline preview and show its revision hash. Stop before sending reference assets or submitting any paid video generation. Ask for explicit approval of the displayed revision, provider and batch. A revised prompt, reference, provider, paid retry or larger batch needs approval for the changed scope. Once the approved batch is submitted, polling, downloading and editing proceeds without another routine approval.

## 3. Generate and finish

Use the approved provider. Preserve provider task IDs and task status, download each usable clip promptly and review it before editing. Compare performances and dialogue to the script, check motion artifacts and continuity at cuts, and request approval for any pickups requiring new paid calls. Avoid re-submitting a job whose submission result is uncertain.

Read [editing and delivery](references/editing.md). Use the requested editor. Default to Resolve when connected and no editor is specified. Build and verify the cut, assemble dialogue, music and effects as available, and sync subtitles to the final audio. Export a captioned MP4, clean master and SRT where supported, plus the editable project or editor handoff. Check the actual output files, playback, audio, subtitles and final duration. Report what was completed and any stage that still requires connection or assisted editing.
