# Onslaught indicator — approved Crimson implementation

**Crimson approved and packaged on 28 November 2026**, keeping version 0.4.11.
The interactive color-study page has been removed at the author’s request.
[Release](https://github.com/JWZY/RavenswatchModManager/releases/tag/carmilla-rework-v0.4.11)
· [Current extracted values](evidence/onslaught-0.4.11-visual.json)
· [Original pink palette, historical](evidence/onslaught-0.4.11-original-visual.json)
· [Revision checks](releases/0.4.11-checks.json)

## Applied values

| Use | Hex | Stored RGBA, rounded |
| --- | --- | --- |
| Material `u_color` and armed icon fallback | #B00924 | (0.690196, 0.035294, 0.141176, 1) |
| Material `u_color_b` | #E32636 | (0.890196, 0.149020, 0.211765, 1) |
| Icon low point | #650719 | (0.396078, 0.027451, 0.098039, 1) |

Five icon-ramp keys retain their original normalized positions:

| Position | Color |
| --- | --- |
| 0 | #E32636 |
| 0.293051 | #B00924 |
| 0.410876 | #650719 |
| 0.516616 | #B00924 |
| 1 | #E32636 |

The inactive icon stays approximately **#FFFCEE**. Timing, textures, gradients,
scrolling and visibility rules are unchanged. Hex values directly express stored
RGB channels; final appearance also depends on the engine’s shader and blending.

## What renders it

This is cooked UI/material data, not Lua drawing code.

1. `EntitySettings/GameUis/Common_Ui/Life_Bar_Hero_Carmilla.entity.ot.EntitySettingsResource.gen`
   reads `Hero_Carmilla / Skill Attack Special Rush / Onslaught Armed for Dash`.
2. `Onslaught Highlight Visible Tester` gates `Onslaught Highlight UI` in the
   inherited life bar’s `Dash` slot. Tests reference armed state, life-bar
   visibility and a DASH ability-controller listener.
3. `Dash Icon Color Selector` reads `Onslaught Icon Color Anim` when armed.
4. The highlight uses `FX/Textures/Other/UI_Dash_Glow.png` and the private material
   `FX/Materials/UIFX_Carmilla_Onslaught_Glow.mat.ot.Material.gen`.
5. The material references `shaders/FX/Dt_2DUI_TexMul.px.ot`,
   `shaders/2DVertexShader.osl`, `Square_White_Alpha50.png` and `Noise_B_50.png`.

The revision script locates the two named Vec4 shader parameters and checks the
source values before editing. It updates the serialized icon color ramp and the
selector’s armed fallback, preserving references and accessors. The five-key ramp
uses the layout documented in `src/rsmm/engine/vfx_codec.py`.

## Evidence boundary

The author confirmed the existing Onslaught trigger, rarity ratios and indicator.
Crimson was selected from the browser study and is now verified in the revised
archive; its final in-game appearance has not been separately playtested.
The original palette was approximately #FF0149 / #FF5DC4 / #BB1038.

The browser study used placeholder artwork and CSS glow. The actual mask,
material textures, shader and inherited icon artwork are absent locally. It did
not reproduce native texture motion, blending, HDR/bloom or animation timing.
The extracted current values remain available above without keeping the study page.
