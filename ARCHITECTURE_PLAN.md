# Clean Architecture Plan — Multi-Channel YouTube Automation Pipeline

## 1. Architectural Principles (Ports & Adapters / Hexagonal)
- **Dependency Rule:** Outer infrastructure (Remotion, Piper/Kokoro, `faster-whisper`, `ffmpeg`, `youtube-studio-mcp`) depends on inner `core/` interfaces—never the reverse.
- **Swappable Providers:** Swapping local Piper TTS for ElevenLabs, or Remotion/Nano Banana for Veo 3 API, requires only a new adapter—zero changes to domain models, channel configs, or QA rules.
- **Strict Channel Isolation:** Every pipeline run is scoped to a single `channel_slug` validated against `config/channels.yaml`.

---

## 2. Directory Layout (`bhavuk/youtube/pipeline/`)

```text
pipeline/
├── core/
│   ├── domain/
│   │   ├── models.py          # ChannelProfile, TopicBrief, Scene, Script, RenderManifest, QualityReport
│   │   └── rules.py           # Neuro-attention & LUFS thresholds (-14 LUFS, -1.0 dBTP, <=5s static cap)
│   ├── ports/
│   │   ├── tts_port.py        # synthesize(text, voice_cfg) -> AudioResult
│   │   ├── caption_port.py    # align(audio_path) -> list[WordTimestamp]
│   │   ├── visual_port.py     # generate_scene(prompt, aspect) -> AssetPath
│   │   ├── renderer_port.py   # render(manifest, template_id) -> VideoPath
│   │   ├── master_port.py     # master_audio(video, music, sfx) -> MasteredVideoPath
│   │   └── publisher_port.py  # upload(channel_id, video, thumb, meta) -> PublishResult
│   └── use_cases/
│       ├── produce_video.py   # Orchestrates TTS -> Captions -> Visuals -> Remotion -> Master -> QA
│       └── run_neuro_qa.py    # Validates LUFS, true peak, silence gaps, and visual cut velocity
├── adapters/
│   ├── tts_local.py           # Piper TTS / Kokoro-82M local CPU adapter
│   ├── captions_whisper.py    # faster-whisper word-level timestamp adapter
│   ├── visuals_charts.py      # Matplotlib/Pillow data chart generator (Untold Empires)
│   ├── audio_ffmpeg.py        # ffmpeg loudnorm (-14 LUFS), ducking (-25/-30 LUFS), SFX mixing
│   ├── qa_ffmpeg.py           # ffmpeg ebur128 & silencedetect inspector
│   ├── publisher_mcp.py       # youtube-studio-mcp adapter with channel_id safety check
│   └── remotion/              # Node/React headless video renderer
│       ├── package.json
│       └── src/
│           ├── compositions/
│           │   ├── CosmicWhatIf.tsx     # 16:9 & 9:16 sci-fi template
│           │   └── UntoldEmpires.tsx    # 16:9 & 9:16 moody documentary + chart template
│           └── components/
│               ├── AnimatedCaption.tsx  # Word-timed highlighted captions
│               └── SceneMotion.tsx      # Ken Burns, spring transitions, pattern interrupts
├── cli.py                     # Single entrypoint: `python -m pipeline.cli produce --channel ... --script ...`
└── tests/
    ├── test_domain_rules.py
    └── test_neuro_qa.py
```

---

## 3. Execution Phases

1. **Phase 1 — Core & Tests:** Create `pipeline/core/` models, ports, `NeuroQA` rules, and unit tests.
2. **Phase 2 — Open-Source Adapters:** Set up Python `.venv` (`piper-tts`/`kokoro`, `faster-whisper`, `matplotlib`) and `adapters/remotion/` (`remotion` + React templates).
3. **Phase 3 — Audio Mastering & QA Gate:** Implement `audio_ffmpeg.py` (`-14 LUFS`, `-1.0 dBTP`, `-25 to -30 LUFS` music bed) and `qa_ffmpeg.py` (blocks any video with dead air >0.8s or static frames >5s).
4. **Phase 4 — End-to-End Smoke Test (Short):** Render a **35–45s Short** for `science_what_if` (*"What If Earth's Magnetic Field Flipped?"*) and deliver it via Telegram for review.
5. **Phase 5 — Second Channel & OAuth:** Render 1st Short for `wealth_history_untold` (*Thomas Midgley Jr.*) and wire `youtube-studio-mcp` once Google OAuth credentials are added.
