# Nano Banana (Gemini image) prompts for cite-or-die

Use these later to generate prettier replacements for the rough.js images in this folder.
Drop the results next to the originals with the same file names, and the README `<picture>` tags keep working.

## How to use

1. Generate the **style anchor** (P0) first and keep that conversation open. Upload the anchor when you make each following image, so line weight and colour stay consistent.
2. Paste the **STYLE BLOCK** at the top of every prompt. Do not shorten it.
3. Let the model draw **no text at all**. Wordmark, tagline and labels are added afterwards (Figma, or re-run `node render.mjs` and composite). The models still garble short words, and they garble Chinese badly.
4. If the style drifts, start a fresh chat, paste the STYLE BLOCK and re-upload the anchor.
5. For dark versions use P7 on the finished light image instead of re-prompting from scratch.

## Palette (give these hex values verbatim)

| Role | Light | Dark |
|---|---|---|
| Paper | `#F7F1E3` | `#191612` |
| Ink (all outlines) | `#1F1B16` | `#EFE7D4` |
| Rattan / ochre (one small fill) | `#D9A23A` | `#D9A23A` |
| Red pen (strike, tag only) | `#C8372D` | `#E4483C` |
| Soft grey-brown (hatching, secondary lines) | `#6B6255` | `#BDB3A0` |

## STYLE BLOCK (paste at the top of every prompt)

> A minimal editorial sketchbook illustration, drawn with a pen on warm paper. Flat background colour #F7F1E3 with a very faint paper grain. All outlines are warm near-black #1F1B16, slightly wobbly hand-drawn pen lines, a little heavier at the start of a stroke and lighter at the end; corners overshoot slightly and a few outlines are deliberately left open, like a quick sketch. Shading is only sparse 45-degree hatching, no gradients, no drop shadows, no 3D. Colour is used sparingly as flat fills that sit a few pixels off the line work, like a misregistered print: one small patch of rattan ochre #D9A23A, and red pen #C8372D used only for the strike-through marks. More than half of the canvas is empty paper. Calm, warm, a little wry, like a newsroom notebook. Every sheet, tag, screen and sign is blank: the image contains no letters, no words, no numbers, no symbols and no logos of any kind.
>
> Avoid: any company logo or brand mark, anything resembling Anthropic or Claude (no star, asterisk or sunburst mark, no terracotta or coral orange, no hand-and-network-node motif), neon or purple-blue gradients, photorealism, real people or celebrity likenesses, text of any kind.

## P0. Style anchor (make this first)

> [STYLE BLOCK] Draw a 1:1 style sheet on a clean grid of six separate small objects with generous space around each: a note slip with three scribble lines and one thick red pen strike across it, a red pen, a pair of round glasses, a green eyeshade visor, a pencil, a paper clip. All six share the same line weight, wobble and hatching density. Only the visor has a flat fill (muted green #6F8A55), only the slip has a red strike, only the paper clip carries the ochre #D9A23A patch.

## P1. Hero (839 x 360, use 2.33:1 or 21:9 and crop)

Replaces `hero-light.png`. The left 45% stays empty because the wordmark and tagline are added later.

> [STYLE BLOCK] Wide banner. The left 45% is completely empty paper. On the right, two simple blob-bodied sketch characters stand facing each other on a short hatched ground line. The left one is a reporter with a smile, a pencil tucked behind the ear and a small ochre scarf; the right one is a fact-checker wearing round glasses and a flat green eyeshade visor, with a flat unimpressed mouth. The reporter hands over a small stack of blank note slips. The fact-checker holds a red pen in the other hand. The top slip has a bold red pen strike-through across its scribble lines. Above the stack hangs a small blank tag on a short string, shaped like a luggage label, with a thin red outline and nothing written on it. The characters are simple and expressive, not cute mascots, and clearly not any real person. Keep the right edge about 6% clear of the border.

Then composite the text in your own tool: "cite-or-die" (wordmark, Excalifont), "Research agents that cite — or die.", and the tag text "KILL: quote not found" in red.

## P1-zh. Hero, Chinese variant

Same image as P1. Only the tagline overlay changes to 「每一句都要有出处，不然就毙掉。」, set in LXGW WenKai. Do not ask the model to draw Chinese.

## P2. Flow (839 x 300, 2.8:1)

Replaces `flow.png` / `flow-dark.png`.

> [STYLE BLOCK] Wide four-panel sketch, left to right, joined by small hand-drawn curved arrows; no panel borders. Panel 1: one editor figure in a flat cap whose single line splits into three lines ending at three blank cards (the middle card carries the ochre fill). Panel 2: three small reporter figures side by side, each with a pencil behind the ear and a blank slip held against the chest. Panel 3: one fact-checker figure with round glasses and a green eyeshade, holding a red pen next to three blank stacked tags; the lowest tag has a red strike across it, the middle tag has the ochre fill. Panel 4: two blank sheets side by side; the right one shows two scribble lines, one with a thick red strike, one with an ochre underline. Leave a clear band of empty paper under every panel (about 30% of the height) for captions that will be added later.

Overlay: step numbers 1 to 4, titles "Brief", "Reporters", "Fact-checker", "Editor", the captions, and "KEEP / FIX / KILL", "report.md", "ledger.md".

## P3. Ledger page (use as a decorative frame, not for the data)

The real ledger is rendered by `render-ledger.mjs`. If you want a prettier background for it:

> [STYLE BLOCK] Portrait sheet of lined ledger paper lying slightly rotated on a warm paper background, seen straight from above. A vertical red margin line near the left. Faint horizontal rules. Along the top, an empty header band with a hand-drawn ochre underline. Two empty rubber-stamp frames in red pen outline at the margin, slightly tilted. Absolutely no writing anywhere. Large empty central area.

## P4. Plugin icon (1:1, must read at 64 px)

Replaces `icon.png`.

> [STYLE BLOCK] Square app icon. Centred, a single blank note slip with a small ochre tab at its top-left corner and two thick short scribble bars, slightly rotated; a second slip peeks out behind it. One bold diagonal red pen strike runs across the front slip and overshoots both edges. Heavier line weight than usual so the shape survives at 64 pixels. Paper background fills the whole square edge to edge, no rounded corners, no border, 12% margin around the subject.

## P5. Optional square mascot (avatar)

> [STYLE BLOCK] A single friendly blob-bodied fact-checker with round glasses, a flat green eyeshade visor and a red pen held like a conductor's baton, facing three-quarters left. Heavier outline than usual. Only the visor has a fill. Centred with 15% margin on flat #F7F1E3.

## P6. Three small feature icons (3:1, to be cut apart)

> [STYLE BLOCK] Three objects in a row with equal visual weight, no dividers: a magnifying glass over a blank slip (every claim has a source), a red pen mid-stroke (an independent checker), a ledger book with one blank row crossed out in red (nothing hidden). Only the middle object carries the ochre patch.

## P7. Dark variant of any finished image

> Redo this exact image as a dark version. Keep the composition, every line position and shape identical. Change only the colours: background #191612, all warm near-black outlines become warm ivory #EFE7D4, hatching becomes #BDB3A0, red pen becomes #E4483C, keep the rattan ochre #D9A23A and the muted green. Keep the same aspect ratio. No text, no logos, no gradients.

## Common negatives (append if the model drifts)

> No logos, no company marks, no Anthropic or Claude marks, no star or asterisk or sunburst symbol, no terracotta or coral orange, no hand-with-network-nodes motif, no purple-blue gradient, no photorealism, no real people, no text, no letters, no numbers.
