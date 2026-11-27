# Script, look development and prompts

## Visual style selection

Use this menu as a starting point. Adapt the recommendation to the actual script and accept any user-defined brief.

| 选择 | 画面特点 |
| --- | --- |
| 1. 国漫二维 | 利落线稿、分层色块、动作轮廓清晰 |
| 2. 日系动画 | 赛璐璐明暗、鲜明表情、动画电影式布光 |
| 3. 韩式条漫 | 干净精细的线条、柔和渐变、适合竖屏人物特写 |
| 4. 水墨国风 | 墨线、留白、纸张质感和克制的色彩 |
| 5. 三维卡通 | 立体角色、圆润造型、柔和的体积光 |
| 6. 自定义 | 用文字描述、上传参考图，或组合上面的风格 |

Record the chosen look as a short reusable brief covering linework or rendering technique, shape language, palette, shading, texture and lighting. When a reference image is for style only, borrow those traits and keep character identity tied to the approved character designs. If the user asks for different looks by scene, label each look and its scene scope. When a change affects an existing project, preserve script facts and character identifiers and update the affected art and motion prompts.

## Script breakdown and visual development

- Map script paragraphs and dialogue to scene IDs. Record location, time, atmosphere, emotional turn, dramatic function and continuity state for each scene. Use a timed read so long lines have a plausible speaking window. Plan transitions, reverses, reaction shots and inserts only where they help the story.
- For each recurring character, record face shape, silhouette, hair, palette, costume, fixed accessories, relative height and expressions. Establish one canonical image before editing or generating its turnarounds. Keep lens, scale, neutral pose and lighting consistent across views. Preserve deliberate costume changes as variants.
- Record floor plan or spatial anchors, entrances, camera axis, foreground/background hierarchy and time-of-day palette for each recurring location. Create neutral masters and script-specific states such as rain or a damaged room. For an important prop, add close details and alternate views as needed. Precompose or track plot-critical lettering, dates and signs as editable graphics and verify the exact text in the cut.
- For each shot, record its ID and scene, script beat, framings, asset IDs with reference-file paths and order, planned edit in/out, generation length, prompt and dialogue/audio plan. Preserve the incoming and outgoing poses, screen direction, eyeline, location state and lighting. Record the actual take and actual cut times in the final edit manifest.

## Seedance 2.5 prompt example

The shot uses two approved reference images in order, with an optional third reference for a recurring prop. Use the syntax for the selected provider and bind each reference explicitly.

> 参考图1锁定林岚的短发轮廓、墨绿雨衣和银色耳钉。参考图2锁定站台结构、左侧荧光灯与雨夜冷色光。竖屏漫画质感，中近景，林岚站在立柱右侧，双手握着票根。0–2秒，雨滴沿棚沿滑落，镜头缓慢推近。2–4秒，她听见画外脚步声，眼睛先移向画面左侧，随后轻微抬头。4–6秒，镜头停稳，保持她朝左的视线和票根位置，留出反打切点。保留雨声和画外脚步，画面无文字。

For exact scripted speech, quote the line if using provider audio and request a quiet background. Compare the result word for word. If unreliable, use cleared voice assets or a connected TTS service and mix dialogue separately. Match subtitle timings to the delivered speech. Avoid simultaneous external narration and mismatched on-screen lip movement. For explicit first/last-frame generation, use frame roles in the API. Use separately attached reference images in multimodal mode. Consult the [official prompt guide](https://docs.volcengine.com/docs/ark/seedance-2-5-prompt-guide?lang=zh).
