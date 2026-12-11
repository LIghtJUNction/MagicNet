# MagicNet · Switchyard / 各行其道

> **Archived draft — superseded by [One link](../one-link/).**
> The owner rejected this film’s visual direction and asked for the current promotional focus to be zero manual configuration after installation, using one subscription URL. This directory preserves the earlier production source; it is no longer the recommended film. The four separate README feature GIFs are outside that rejection scope.

A browser, a player and a chat app start on the same phone. Follow one marble as the browser switches from proxy to direct. The wider view reveals how all three routes fit on the handset.

This 32-second film uses an original kinetic model, Chinese typography, synthesized music and contact sounds. Select English, Russian or Chinese subtitles in your player. The clay-like controls illustrate software behavior. For installation and the actual interface, see the [project guide](../../../README.md).

## What the marbles show

| Time | Picture | Product behavior |
| --- | --- | --- |
| 00–04 s | One impact fills the concentric channels. | Visual introduction. The marble count and speed carry no throughput measurements. |
| 04–12 s | Three app lanes separate. The browser’s switch changes direction in the gap between two marbles. | [Application rules](../../../recipes/magicnet/BEHAVIOR.md) can route individual apps through a proxy or directly. |
| 12–16 s | Three arcs lift into a Wi-Fi symbol. | A configured Wi-Fi list can choose direct at home and use routing rules elsewhere. This is an example policy. |
| 16–20 s | The dial steps through A, B and C. | Manual node selections persist while the chosen node is available. The letters stand for example nodes. |
| 20–24 s | A failed transfer stops, returns, then travels over a second channel. | [SUB-020](../../../recipes/magicnet-network-runtime/SUBSCRIPTION_CONTRACT.md) allows one retry of an eligible public HTTPS subscription through the module’s own verified local listener, within the original time budget. |
| 24–32 s | Pull back from the lanes to the handset and the project icon. | MagicNet supports rooted Android arm64 with Magisk, KernelSU or APatch. |

## Production

The [Motion Skills](https://github.com/LIghtJUNction/motion-skills) direction combines mechanical assembly, material events, type reveals, original scoring and GIF delivery. The older [Signal film](../signal-film/) followed luminous paths to an interface. Here, objects carry decisions. The switch must finish moving before the next ball arrives. The last pullback turns the separate controls into one pocket-sized mechanism.

[plan.json](plan.json) is the shared event clock. [studio.cpp](studio.cpp) and [shots.inc](shots.inc) build the surfaces, switches and moving camera in 3D. [score.py](score.py) synthesizes the 120 BPM stereo score and contact sounds. [finish.py](finish.py) sets type, uses the repository icon and muxes the selectable subtitle tracks. The GIF covers 4.4–10.4 seconds and cuts back to the three applications.

## Rebuild on Linux

Use a C++17 compiler, Python 3, NumPy, SciPy, SoundFile, Pillow, OpenCV, Fontconfig, Inter, Noto Sans CJK SC, and FFmpeg with libx264. Run from this directory. Keep several GB free for frames. Lower STUDIO_WORKERS on a small machine.

```sh
sh build.sh
python3 render.py draft
python3 finish.py board
python3 score.py --plan plan.json --stems
STUDIO_WORKERS=5 python3 render.py final
python3 finish.py final
python3 verify.py
sh preview.sh
```

The renderer resumes complete frames. After changing geometry or timing, move the old frames and draft directories aside before rendering the new cut. The final pass samples at 2880 × 1620, then filters to 1920 × 1080 at 30 fps.

Check the encoded film at full speed and at phone width. Watch for a marble entering a moving switch, type touching the dial, a second retry, unreadable captions and clicks at the tail. The verification script checks the streams, every decoded picture, cue counts and PCM levels. Those measurements cover file integrity. The visual and listening reviews are separate.
