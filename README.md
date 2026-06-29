# azure-content

Content repo for the **Azure** topic in graphl-ux. Designed to load at runtime; no
content logic lives in the app code. Follows the **manifest + notebook-as-source-of-truth**
contract.

## Layout

```
azure-content/
  manifest.json     # wires modules: notebook ref + per-section overlay (scene/spine/role/highlight/focus/audio)
  DESIGN.md         # the visual house style (calm filled blocks, palette, reel chrome)
  notebooks/        # the 14 teaching .ipynb (the prose + code source of truth)
  scenes/           # reserved — scenes live in the graphl-ux app (src/scenes), not here
  tts/              # narration scripts (per-section split pending)
  audio/            # generated .wav narration (pending)
  scripts/          # build_manifest.py (regenerate manifest), colab_generate_audio.ipynb (.tts -> .wav)
```

## Contract

- The **notebook is the single source of truth** for a module's prose and code.
  The manifest only *wires* — it never duplicates notebook content.
- The app splits each notebook at every `## ` heading into **sections** (= pages).
  A section's diagram **images (`![]()`) are stripped** — the scene replaces them.
- The manifest overlay attaches, per section: a `scene` id (the diagram), a
  `spine` flag (drives feed-mode flow), an optional `role` (e.g. `hook`), optional
  `highlight`/`focus` (scene node ids the camera frames / lights), and an `audio`
  stem. Sections are matched to the overlay by normalized heading.
- **Scenes live in the graphl-ux app** (`src/scenes/azure-*.ts`), authored with the
  engine's pattern helpers — **not** here. The local `scenes/` dir is reserved
  (`.gitkeep`). Here you only reference a scene **by id**.

## Scenes (built, in the app)

Three faithful ports of the NodeMap `azure*` scenes, one per topic:

| Scene id | Covers | Module(s) it rides |
|---|---|---|
| `azure-fundamentals` | service/deployment models · connecting to Azure (ARM) · Geography ⊃ Region ⊃ Zone ⊃ DC | 01 |
| `azure-identity-governance` | Entra ID tenant · ARM scope ladder (MG ⊃ Sub ⊃ RG) · RBAC/Policy/Locks · workload identity federation handshake | 02 |
| `azure-network-traffic` | Internet → Front Door → VNet (AGW subnet → app subnets); NSG vs ASG, stateful flow | 06 |

## Status

- **14 notebooks** copied from `~/Projects/azure` (a 14-module AZ-900→AZ-104 curriculum).
- **All 14 modules wired** in `manifest.json` — the full course loads as one
  continuous flow. Three ride a dedicated scene with per-section `highlight`/`focus`
  (01→azure-fundamentals, 02→azure-identity-governance, 06→azure-network-traffic).
  The other eleven ride the most topically related scene as a **full-strength
  backdrop** (no spotlight — their content has no matching scene nodes; every
  section on the spine, first = hook). Give any of them its own diagram later by
  authoring a scene in graphl-ux and replacing its `backdrop` entry in
  `scripts/build_manifest.py` with a real overlay map.
- **Per-section `.tts` authored** for all 14 notebooks — **119 scripts**
  (`tts/NN-SS-slug.tts`), one per slide section, written from scratch from each
  `## ` section per the TTS guidelines (plain spoken prose — no markdown, tables,
  or code; acronyms spelled out). The 11 recap/decision outros dropped from the
  slide list (10 × "Putting it together" + 1 × "Closing") are deliberately
  **silent** (no `.tts`), leaving intentional gaps in the `NN-SS` numbering.
- **Per-section `audio` wired** in `manifest.json` — every one of the 119 sections
  references `audio/NN-SS-slug.wav`. The `.wav`s are **generated separately** on
  Colab (`scripts/colab_generate_audio.ipynb`, ChatterboxTTS) and committed from
  there; until a clip exists the app 404s on it (auto-advance halts) rather than
  narrating. `scripts/build_manifest.py` re-derives the `audio` field from the
  `.tts` by `NN-SS` prefix, so a heading edit can't break the wiring.

## Serving

graphl-ux fetches this repo at runtime over raw GitHub
(`https://raw.githubusercontent.com/schemabotview/azure-content/main/…`). No app build
bundles this content; the app ships only the render engine + scenes + concept registry.
