# MagicNet illustrated README

Four six-second loops introduce the user tasks in [the project guide](../../../README.md). The illustrations use a fixed camera, large shapes and brief pauses so each operation remains readable in a narrow README column. The palette follows the restrained style of the author's other project guides.

| Loop | What to follow |
| --- | --- |
| `magicnet-install.gif` | A ZIP module enters a rooted Android phone, followed by a restart and an enabled module |
| `magicnet-subscription.gif` | A supplied subscription passes through an import step and fills the node list |
| `magicnet-routing.gif` | A browser's setting changes its exit while the other applications keep their routes |
| `magicnet-nodes.gif` | A pointer selects B, and the selector and active path follow that choice |

Both Proxy and Direct pass through MagicNet in the routing illustration. The separate Bypass policy is explained in the README table. Node letters are examples. The moving dots illustrate traffic direction and carry no latency or throughput measurements. The images illustrate the operations described in the [user guide](https://github.com/LIghtJUNction/magicnet-android/blob/main/docs/user-guide.md).

## Render

Use Python 3, Pillow and the DejaVu Sans fonts. From the repository root, render all four scenes with the following command.

```sh
python3 docs/promo/readme-gifs/render.py dist/readme-gifs
```

Append a scene name to render one loop, for example `magicnet-routing`. The renderer samples 120 frames over six seconds at 1200 × 336. GIF encoding merges identical held frames while retaining their duration. A shared 96-color palette keeps static edges stable.

The [Motion Skills](https://github.com/LIghtJUNction/motion-skills) direction and GitHub GIF delivery workflow informed the composition and publication. Each panel has one real destination, described by localized alt text. The earlier [Switchyard film](../switchyard/) remains a separate full-length presentation.

## Publish and review

Keep generated GIFs in an ignored output directory. Attach them to a versioned media release with `--latest=false`, verify the assets, then use their fixed release URLs in all four README files. The latest software release remains the installation destination.

Review decoded images at full size and at phone width, then watch the complete loops in the public README. Check the browser's changed route, unchanged routes of the other apps, the pointer's selection, the installation sequence and each loop's join. Preserve the current release and source fields used by `scripts/recipe_pins.py` when updating the guides.
