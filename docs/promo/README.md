# MagicNet promotional film

A 36-second abstract product overview: subscriptions, routing, the web console and CLI, and the explicit TUN/eBPF modes. The film uses conceptual graphics rather than recorded device UI. TUN is the default; eBPF depends on device capabilities. Product behavior and verification remain documented in the [main guide](../../README.md).

## Reproduce

Use Node.js 20 or later, FFmpeg with libx264/AAC, and DejaVu Sans. The single rendering dependency is pinned in `package-lock.json`.

```bash
cd docs/promo
npm ci
npm run audio
npm run render -- --audio dist/soundtrack.wav --output dist/magicnet-promo.mp4
npm run render -- --poster 33.5 --output dist/poster.png
```

The export is 1920 × 1080 at 60 fps, with H.264/yuv420p video, AAC stereo audio and fast-start metadata. `--width 960 --height 540 --fps 30` exports a lightweight preview. `--force` replaces an existing output. `--font /absolute/path/font.ttf` selects a compatible font.

## Shot plan

| Time | Visual | Message |
| --- | --- | --- |
| 0–5 s | A point ribbon resolves into a sphere | Your network. Your rules. MagicNet for rooted Android. |
| 5–8.75 s | The sphere moves beside three readable rows | Subscriptions, routing policies and network control. |
| 8.12–11.8 s | A continuous move through spatial cards | Choose routes for your apps. |
| 11.2–17.3 s | Three aligned control-plane layers | Android apps and domains; rules, DNS and nodes; the network runtime. |
| 17–25 s | Coherent sphere, torus, ribbon and wave morphs | TUN by default; eBPF when the device supports it. |
| 25–29.35 s | A focused sphere with four supporting panels | Subscriptions, routing, control and supported root managers. |
| 29.35–36 s | The points settle into an M | MagicNet, open source, and the project address. |

`studio/film.mjs` is the source of truth for copy, timing and composition. The helpers in `vendor/` preserve point identity, spatial projection and typography timing. `tools/soundtrack.mjs` synthesizes the ambient score without external audio samples.

## Publication

Keep generated video, audio, stills and `node_modules` in ignored paths. Publish the MP4 as a GitHub user attachment, put the exact stable attachment URL on its own README line, and provide a separate Release asset download. Check the rendered native player and playback after pushing. Media and LFS pointers do not belong in Git.

## Source and license

Adapted from [motion-skills](https://github.com/LIghtJUNction/motion-skills/tree/b003ab778a229b08fa49533a2808ac8ba5f2d53c), commit `b003ab778a229b08fa49533a2808ac8ba5f2d53c`: the three motion helpers, rendering tool, synthesized score and film composition. The MagicNet copy and scene labels are specific to this project. The upstream MIT notice is preserved in [vendor/LICENSE](vendor/LICENSE). DejaVu Sans remains under its own font license.
