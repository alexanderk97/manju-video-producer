# 漫剧制作助手

An all-in-one 漫剧 GPT creator.

把剧本粘贴到 ChatGPT 或 Codex，选择画风，生成角色多视图、场景和分镜。确认镜头与费用后，助手可通过火山方舟 Seedance 2.5 生成视频，并在已连接的剪辑软件中剪辑，或在本地合成 MP4。

## Windows 一键安装

**使用 Windows 11、Windows PowerShell 和 WinGet。** 安装程序会放好 Skill，并在缺少工具时自动用 WinGet 安装 ChatGPT 桌面版、Python、FFmpeg 和 FFprobe。已安装且可用的工具会跳过。Windows 若弹出安装确认，请按提示操作。安装过程会接受软件包和来源的安装协议。

打开 **开始 → Windows PowerShell**，复制下面整行并按回车。命令会从本仓库下载安装程序，核对文件后开始安装。可以先查看 [安装程序](install-windows.ps1)。

```powershell
$installer = Join-Path $env:TEMP 'manju-install-windows.ps1'; Invoke-WebRequest -UseBasicParsing -ErrorAction Stop -Uri 'https://raw.githubusercontent.com/alexanderk97/manju-video-producer/main/install-windows.ps1' -OutFile $installer; if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ne 'a74a69ba5a571b6a31f7068bf9b6fb20aedc09168197a2bc404c06ddc259c9a6') { throw 'Installer checksum mismatch.' }; Unblock-File -LiteralPath $installer -ErrorAction Stop; powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File $installer
```

安装完成后，重开 ChatGPT 桌面应用，进入 **Codex** 的本地对话，输入 `$manju-video-producer`。安装程序会自动处理内含的 Skill 压缩包。若提示缺少 WinGet，请在 Microsoft Store 安装或更新 **应用安装程序（App Installer）**，再运行同一条命令。 [Windows 桌面应用](https://learn.chatgpt.com/docs/app/windows) · [Microsoft WinGet](https://learn.microsoft.com/windows/package-manager/winget/)

如所用剪辑软件是**国际版 CapCut Desktop**，可在上面命令最后加 `-InstallCapCut`。DaVinci Resolve 和中国大陆版剪映通过各自的官方渠道安装。需要在软件内生成可编辑工程时，由交付人员配置与剪辑软件的连接。仅需成片时，可通过 FFmpeg 在本地导出带字幕的 MP4。

## 首次使用前

登录 ChatGPT，并按[中文安装与方舟充值指南](安装与方舟充值指南.md)操作。首次使用 Seedance 2.5 时，需由账户所有人充值、开通模型和设置自己的方舟 API Key。安装程序无需输入密钥和付款信息。

## Mac 和 ChatGPT 网页版

下载 [Skill ZIP](manju-video-producer.zip)，按[中文安装指南](安装与方舟充值指南.md)选择安装方式。Skill 源文件位于 [manju-video-producer](manju-video-producer/) 文件夹。
