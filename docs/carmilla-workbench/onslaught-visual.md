# Onslaught indicator — released implementation and color study

Inspected the published **0.4.11 ZIP**, SHA-256
`9ac177ea80654192afe4eee048885a78a2eac8a223dc04b7f06765297e666c7e`.
[Release](https://github.com/JWZY/RavenswatchModManager/releases/tag/carmilla-rework-v0.4.11)
· [Extracted values and asset hashes](evidence/onslaught-0.4.11-visual.json)
· [Live color study](http://127.0.0.1:8765/#onslaught-look)

The author confirmed exact Onslaught rarity scaling and the current DASH
indicator/recolor on 28 November. The current color looks too pink; darker
crimson / dark red is the requested direction. This is visual refinement, not
an unresolved implementation check. No new palette has been approved or packaged.

## What renders it

This is **cooked UI and material data**, not Lua drawing code. The release tag’s
repository tree does not contain the Carmilla builder used on the other machine,
so the release ZIP itself is the evidence for this implementation.

1. `EntitySettings/GameUis/Common_Ui/Life_Bar_Hero_Carmilla.entity.ot.EntitySettingsResource.gen`
   reads `Hero_Carmilla / Skill Attack Special Rush / Onslaught Armed for Dash`.
2. `Onslaught Highlight Visible Tester` gates `Onslaught Highlight UI`, attached
   to the inherited life bar’s `Dash` slot. Its tests reference armed state,
   life-bar visibility and a DASH ability-controller listener.
3. `Dash Icon Color Selector` reads `Onslaught Icon Color Anim` when armed.
   The inactive fallback is approximately `#FFFCEE`.
4. The highlight picture uses `FX/Textures/Other/UI_Dash_Glow.png` and the
   private material `FX/Materials/UIFX_Carmilla_Onslaught_Glow.mat.ot.Material.gen`.
5. That material references `shaders/FX/Dt_2DUI_TexMul.px.ot` and
   `shaders/2DVertexShader.osl`. Its texture parameters reference
   `Square_White_Alpha50.png` and `Noise_B_50.png`.

## The actual stored values

Decoded material parameters (data notation, not an installable script):

```text
u_color         = (1, 0.0039215684, 0.2851672173, 1)  ≈ #FF0149
u_color_b       = (1, 0.3647058904, 0.7686275244, 1)  ≈ #FF5DC4
u_gradient      = 1
u_color_a_range = (0, 0.5)
u_color_b_range = (0, 0.5)
u_texture_scale_B = (1, 1.5)
u_scroll_speed_B  = (-1, 0)
```

Five serialized icon color keys:

| Normalized position | Rounded RGB | Stored RGBA |
| --- | --- | --- |
| 0 | #FF5DC4 | (1, 0.364706, 0.768628, 1) |
| 0.293051 | #FF0149 | (1, 0.003922, 0.285167, 1) |
| 0.410876 | #BB1038 | (0.733333, 0.062745, 0.219608, 1) |
| 0.516616 | #FF0149 | (1, 0.003922, 0.285167, 1) |
| 1 | #FF5DC4 | (1, 0.364706, 0.768628, 1) |

The five keys decode with the color-ramp layout documented in
`src/rsmm/engine/vfx_codec.py`: head, range start/end, key count, then
(position, R, G, B, A). Values were read directly from
`Onslaught Icon Color Anim`’s raw span, with the key count and bounds checked.
The normalized positions are not a recovered duration in seconds.

The high blue content in `#FF5DC4` is a concrete reason this palette reads pink.
Both the glow and the icon animation contain it. Updating just the glow material
would leave pink in the icon’s cycle. Exact perceived color also depends on the
engine’s shader, color-space handling and blending; those are not established by
these parameter values alone.

## What can be previewed here

The local page shows the current palette beside editable candidate colors,
with a phase slider, optional illustrative playback, an armed toggle, presets
and copyable candidate values. Crimson starts at `#B00924 / #E32636 / #650719`;
Dark red starts at `#860C1C / #BE1728 / #410710`. Both are exploratory presets.

The actual mask, two material textures, shader and inherited icon artwork are
absent from this checkout and the release ZIP. The browser therefore uses a
placeholder DASH symbol, CSS glow, and linear interpolation of the recorded
color keys. Playback is an arbitrary three-second demonstration loop. It does
**not** reproduce the native texture motion, blend mode, HDR/bloom, timing or
final in-game brightness. Hex values directly map stored RGB to eight-bit
channels; they are not a proof of the engine’s color-space conversion.

A faithful preview would need those assets and the shader/compositing behavior
recreated in a compatible renderer, or an in-game comparison. An asset swap
cannot be judged from this palette-only preview.

No game assets, release ZIP, local builder or gameplay behavior were modified
for this study.
