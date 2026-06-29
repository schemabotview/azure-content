# CLAUDE.md — azure-content

Guidance for working in this repo. Read alongside `README.md` and `DESIGN.md` —
this file is the orientation; those are the source contracts.

## What this is

A **content repo**, not an app. It holds the **Azure** topic that the `graphl-ux`
app (sibling repo) loads **at runtime**. No content logic, no render engine, and no
scenes live here — the app fetches this repo's `manifest.json` + notebooks over the
network and renders them.

There is **nothing to build, run, or test** in this repo. Changes are content and
JSON. The two executables are `scripts/build_manifest.py` (regenerates
`manifest.json` from the notebooks + an overlay map) and
`scripts/colab_generate_audio.ipynb` (a Colab tool that turns `tts/` scripts into
`audio/` `.wav`s).

## The core contract (do not break)

1. **The notebook is the single source of truth** for a module's prose and code.
   `manifest.json` only *wires* — it must never duplicate notebook content.
2. The app splits each notebook at every `## ` heading into **sections** (= pages).
   Sections match the manifest overlay by **normalized heading text** — a heading
   edit in a notebook must be mirrored in the manifest `heading` field (re-run
   `scripts/build_manifest.py`, which reads headings straight from the notebooks).
3. A section's diagram **images (`![]()`) are stripped** by the app — a **scene**
   replaces them. Don't rely on inline notebook images surviving.
4. **Scenes live in the `graphl-ux` app** (`src/scenes/azure-fundamentals.ts`,
   `azure-identity-governance.ts`, `azure-network-traffic.ts`), authored with the
   engine's pattern helpers — **not** in this repo. The local `scenes/` dir is
   reserved (`.gitkeep`). Here you only reference a scene **by id**.

## Content (the curriculum)

14 notebooks, an AZ-900→AZ-104 textbook (see `~/Projects/azure/CLAUDE.md` for the
full consolidation plan). Three scenes cover three of those modules' topics:

| # | Module | Scene |
|---|---|---|
| 01 | Cloud & Azure Foundations | `azure-fundamentals` |
| 02 | Identity, Governance & Access | `azure-identity-governance` |
| 06 | Networking — VNets, Peering, VPN & ExpressRoute | `azure-network-traffic` |

The other **eleven** modules are also wired, but each rides a topically related
existing scene as a **full-strength backdrop** (`backdrop=True` in
`build_manifest.py`): no `highlight`/`focus`, since their content has no matching
scene nodes, every section on the spine, the first section the hook. Backdrop map:
03 & 07 → `azure-network-traffic`; 04/05/08/09/10/13/14 → `azure-fundamentals`;
11/12 → `azure-identity-governance`. Give one its own diagram later by authoring a
scene in graphl-ux and replacing its `backdrop` entry with a real overlay map.

## Regenerating the manifest

`scripts/build_manifest.py` is the source of truth for `manifest.json`. It reads each
wired notebook's `## ` headings and applies the per-section overlay map (spine / role
/ highlight / focus) defined inline in the script, then writes `manifest.json`. Edit
the overlay map there — never hand-edit `manifest.json` (it'll drift from the
notebooks). Highlight/focus ids must be real node ids from the referenced scene.

## TTS / audio status

**Per-section `.tts` are authored** for all 14 notebooks — **119 scripts** named
`tts/NN-SS-slug.tts` (the `SS` is the section's 1-based order in the notebook), one
per slide section, written from scratch from each `## ` section per the TTS
guidelines (plain spoken prose — no markdown, tables, or code; acronyms spelled out;
code cells and tables described in prose, not pasted). **Outros are silent** (no
`.tts`): the 11 recap/decision closers dropped from the slide list (10 × "Putting it
together" + 1 × "Closing") are skipped, leaving intentional gaps in the `NN-SS`
numbering. (The consolidated notebooks open straight on content, so there are no
intro sections to skip.)

**Per-section `audio` is wired** in `manifest.json` — every section references
`audio/<stem>.wav`. `scripts/build_manifest.py`'s `audio_for` re-derives that path
from the `.tts` by `NN-SS` prefix (never by slug), so a heading edit can't break it.
The `scripts/_ttsgen.py` `author()` helper keys narration by `## ` heading; duplicate
headings use `Heading@@N`. **Next step:** generate `audio/<stem>.wav` with
`scripts/colab_generate_audio.ipynb` (ChatterboxTTS on Colab) and commit them from
there — **a section whose `.wav` does not exist yet 404s in the app** (its
auto-advance halts) rather than narrating, so the clips need generating before the
wired manifest plays end-to-end.

## Source

Notebooks are copied from `~/Projects/azure` (the AZ-104 curriculum).
