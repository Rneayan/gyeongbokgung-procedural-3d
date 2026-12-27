# Gyeongbokgung — Procedural 3D

**An AI-assisted architectural filmmaking experiment, built in Blender with Python.**

![50-shot review board from the original v50 production](media/v50-shot-board.jpg)

Inspired by Gyeongbokgung Palace in Seoul, Airship Studio explored how far an AI-assisted code-driven production workflow can take a detailed cinematic 3D environment: architecture, terrain, props, vegetation, lighting and camera shots.

- [Watch the v50 silent preview (MP4)](media/v50-preview.mp4)
- [Full production story (English)](https://www.airshipstudio.net/en/blog/claude-opus-5-6-guide-vs-my-workflow.html)
- [제작기 (한국어)](https://www.airshipstudio.net/blog/claude-opus-5-6-guide-vs-my-workflow.html)
- [Technical notes and source map](docs/PRODUCTION.md)
- [Reference and material credits](docs/ATTRIBUTION.md)

## What is actually shared?

This is a source-viewable technical portfolio, not a turnkey distribution of the palace. Blender's modeling and rendering engine is used throughout. Original production includes procedural mesh creation, reference data, shader nodes, selected external textures and iterative visual feedback. It is neither a single untouched prompt nor an engine-free renderer.

The repository includes actual historical Python source from the project, an independent example, and selected original render results. The final v50 Blender scene (approximately 2.9 GB), many earlier scene versions, external asset files, unrelated character assets and soundtracks are excluded. Some archived scripts therefore cannot run independently.

## Independent demo

![Generated demo gate](media/procedural-demo.png)

Install Blender 5.3.x (tested on 5.3.1). From the repository root, generate a simplified architectural gate and courtyard using original early modeling functions:

```sh
blender -b --factory-startup --python-exit-code 2 --python src/demo.py -- output
```

On macOS, substitute `/Applications/Blender.app/Contents/MacOS/Blender` if Blender is not in PATH. Choose an empty output directory. The example writes a compressed Blender scene and a PNG. It requires no original reference files, downloaded maps, textures or fonts. Successfully tested with 65,238 mesh faces.

This example is much simpler than the original cinematic v50 environment above.

## Repository structure

- `src/` — independent demo and early geometry helpers.
- `production-reference/early-gwanghwamun/` — initial Gwanghwamun scripts and settings.
- `production-reference/scene/` — archived modeling, material, lighting and revision scripts through v50.
- `production-reference/camera/` — camera and shot planning source.
- `docs/` — technical process and source attribution.
- `media/` — selected original renders and silent preview.

## About

The palace is a visual interpretation for creative research, not a survey-grade cultural heritage reconstruction. Creative direction and review: Airship Studio (Rneayan). AI-assisted implementation: Claude Opus 5.6. Rendering: Blender.

## Rights

Public for inspection, with no general license to reuse. See [RIGHTS.md](RIGHTS.md); platform viewing/forking rights and independent third-party licenses are unaffected.

[Airship Studio](https://www.airshipstudio.net/)
