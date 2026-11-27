# Provider setup and batch execution

For direct Seedance 2.5 calls, the included local Python runner uses Volcengine Ark in Beijing. Enable the selected 2.5 model in the client's account, verify region and model permissions, and inject the client's API key as `ARK_API_KEY` in the runner's environment. Keep the key in a local secret store or protected environment. Use the documented model ID or an enabled Ark endpoint explicitly mapped to the approved version. The runner does not use an OpenAI API key. An existing official Jimeng connector can be used if the client has a 2.5-capable route. Its payload and credentials must come from that API's current documentation. The public Jimeng Visual API and Ark are distinct services. Get approval for Ark if the client requested Jimeng specifically and their Jimeng route cannot run the requested version.

- [Ark Seedance 2.5 setup](https://console.volcengine.com/ark/region:cn-beijing/docs/seedance-2-5)
- [Create task and input constraints](https://console.volcengine.com/ark/region:cn-beijing/docs/create-video-generation-task-api)
- [Query task and download lifetime](https://console.volcengine.com/ark/region:cn-beijing/docs/get-video-generation-task-api)
- [Jimeng Visual API catalogue](https://api.volcengine.com/api-docs/?serviceCode=cv&version=2024-06-06)

## Local runner

Requires Python 3.9+ and network access from the local runner. Save the batch as JSON in the episode folder. Paths are relative to that folder and must point to approved local media. Use 720p as a working default if available, and check the selected model's supported resolution, ratio and duration. No polling or live submission occurs in preview.

```json
{
  "model": "doubao-seedance-2-5-260628",
  "ratio": "9:16",
  "resolution": "720p",
  "generate_audio": true,
  "shots": [
    {
      "id": "S01-SH01",
      "duration": 6,
      "prompt": "参考图1锁定主角造型。参考图2锁定站台结构。竖屏漫画，中近景，雨夜站台。镜头缓推，主角听见脚步后向左抬头，留出切点。仅雨声和脚步。",
      "images": [
        {"path": "assets/CHAR01-front.png", "role": "reference_image"},
        {"path": "assets/LOC01-platform.png", "role": "reference_image"}
      ]
    }
  ]
}
```

```sh
python3 scripts/seedance.py preview /path/to/episode/batch.json
python3 scripts/seedance.py run /path/to/episode/batch.json --approved APPROVED_SHA256
```

Run the second command only after the user approves that preview. Repeating it with the same approval resumes the same state and does not recreate submitted tasks. The runner accepts local PNG, JPEG and WebP references in reference-image, first-frame or first/last-frame mode. For official modes outside this runner's scope, use the connected provider's documented client and keep the same review and tracking steps.

Outputs are in `seedance/<revision>/` beside the batch. The state is a JSON journal. A shot marked `submitting` may already have been accepted. Reconcile its task ID with the provider before proceeding. After verifying the match, replace that shot's state with `{"status":"queued","task_id":"THE_PROVIDER_ID"}` while the runner is stopped. If the provider confirms no task was created, make and approve a pickup batch with a new shot ID. Polling timeout is resumable. A failed shot stays in the journal. Scope pickups to affected shots and keep approved successful takes.
