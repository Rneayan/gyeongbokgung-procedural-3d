# Inside the production

The studio began with a procedural Gwanghwamun prototype, then expanded it into a cinematic Gyeongbokgung environment. The work developed through many incremental versions rather than one unreviewed prompt. Claude Opus 5.6 assisted implementation; creative direction, reference selection, review and revision came from the studio.

## Evolution

- Early prototype: parameterized mesh generation, tile roofs, columns, courtyards and a camera path.
- Layout: refinements based on historical plans, approximate dimensions, actual palace layout, terrain and plant placement.
- Detail: dancheong patterns, window lattices, stairs, stone figures, roof ornaments, courtyards and pavilions; vertex colors, procedural shading and selected external material textures.
- Realism: physically based shading, atmosphere, vegetation and level of detail, prop geometry, paper/fabric and stone surfaces. v49 and v50 refined lanterns, cloth, Gyeonghoeru pillars and stairs, lotus lanterns and gaps underneath the roofs.
- Cinematics: camera locations, day/night lighting, animation and shot-by-shot rendering. Audio is outside this release.

## Source map

- [Early generator](../production-reference/early-gwanghwamun/build.py): initial Gwanghwamun scene generator.
- [Shared mesh utilities](../production-reference/scene/lib.py): the mesh builder and architectural primitives.
- [Palace geometry](../production-reference/scene/palace_real.py): palace layout and structures.
- [v45](../production-reference/scene/make_v45.py): foliage, wood and boat updates.
- [v46](../production-reference/scene/make_v46.py) through [v50](../production-reference/scene/make_v50.py): late-stage refinements, each expecting an earlier saved Blender scene.
- [Camera scripts](../production-reference/camera/): final-stage camera and shot settings.

The archive preserves actual iterative production code with private or unrelated files excluded. Some scripts depend on local scene state, external asset files, platform-specific fonts and prior versions. They are not a turnkey v50 build. The standalone example was executed successfully in Blender 5.3.1 and is independent of the original project files.

## Validation

The demo generated a gate and courtyard from an empty scene: 65,238 mesh faces, a compressed Blender scene and one rendered image on Blender 5.3.1. This validation applies only to the demo. The v50 shot board is from original production, not the small demo.
