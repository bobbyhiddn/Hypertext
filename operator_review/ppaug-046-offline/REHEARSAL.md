# Full-card rehearsal for the Christmas edition

Use this local review branch only. The offline command has two actions. Export produces the complete request for inspection. Inspect can reject a captured response or leave it on hold. Neither action can send a request, repair a card, give approval or update a series.

## Inputs

Use the frozen source inspection in whole-face-01/run-01, the matching v2 inspection in whole-face-02/inspection-02 and v3 in whole-face-03/run-03. Use the review environment recorded in whole-face-04/env.sh, including the metric font for the rarity gate. The metric font is never used to set a card's type. From the review checkout run the following with a new output directory.

```bash
"$PY" -B tools/rehearse_spacing.py "$src" "$prev" "$cur" export "$D/new-pilots" --pilots
```

Omit --pilots for all 120 faces at both sizes. The first six are MIGHTY, SCATTER, CHORUS, CONFUSE, NAKED and CREATION. The index includes the two unchanged backs by digest. A layout with a negative vertical allowance gets a refusal record only. CHORUS gets a conditional repair rehearsal. Its original fourth gap lacks the fifth separator. No source issue is cleared by a rehearsal.

## Inspecting a request

Each request.json binds the edition, v3 limits, candidate selection, source, printed image, original recipe, schema test copy where applicable, actual prompt text and final body. Word recipes retain the original art description in the archived record. The model-facing fields exclude this nonprinted description. The accepted painting in image 1 is authoritative. The printed Lot wording is bound together with its current rule and diagram. No extra reference is allowed by this frozen two-image edition. A changed ranking, new eligible example, changed template or different model stops the check.

The exact body.json bytes are canonical compact UTF-8 JSON. The model identifier belongs in request.json. The one user message contains exactly five parts, in order.

1. Label of the source face.
2. Original PNG as inline data.
3. Label of the verified type and rarity template or verified Lot size template.
4. Its original PNG as inline data.
5. All final instructions, including the role labels, spacing, explicit print content and full negative grammar.

No other text, system instruction, example or edit form is part of this contract. Do not pass these files to the stock renderers. They add other instructions. Body bytes include private original art. Keep them local under the same grant as the deck.

## Inspecting an independently authorized capture

```bash
"$PY" -B tools/rehearse_spacing.py "$src" "$prev" "$cur" inspect w003 15 \
  "$D/requests/w003-15" "$capture" "$new_review"
```

The capture directory must contain exactly two regular files. The adapter follows no paths from the response. A capture is evidence of a claimed run. Hash linkage by itself cannot authenticate the origin of an image.

* response.json contains the original, unmodified JSON response bytes. The offline contract checks modelVersion, one completed model candidate, STOP, no blocking feedback, and a single inlineData PNG. The strict parser refuses extra parts or unknown formats. Do not edit a real response to make the parser accept it. Keep the raw failure for investigation.
* capture.json contains the independent record of that attempt. Use the exact fields below, without additional fields. All SHA-256 values are lowercase hexadecimal. Do not include credentials or request headers.

| Field | Meaning |
| --- | --- |
| contract | hypertext/whole-face-capture/v1 |
| model | Exactly the request's model |
| attempts | Integer 1 for the bounded trial |
| request_sha256 | File digest of request.json, including its terminal newline |
| body_sha256 | Digest of the actual body bytes, without a newline |
| prompt_sha256 | UTF-8 digest of the exact final text part, with no added wrapping |
| reference_sha256 | Ordered array of two PNG digests before base64 encoding |
| response_sha256 | File digest of response.json |
| no_fallback, full_card_generation | Both true |
| postprocessed | False |
| raw_sha256 | Digest of the original decoded image bytes, before normalization |
| raw_mime_type | image/png |
| raw_width, raw_height | Integer dimensions before normalization |

The response must contain one opaque upright RGB image. The shared decoder leaves a 1024 × 1536 PNG unchanged. It uses uniform Lanczos downsampling for a 1664 × 2496 PNG. The legacy 1696 × 2528 option cannot be resized to 1024 × 1536 without changing proportions. It stops before resizing. Normalization never authorizes a visible change in a fixed region.

The adapter rebuilds the request from the pinned inputs, compares both files byte for byte, validates the capture, then stages only card_1024x1536.png, generation.json and generation-provenance.json for the existing v3 inspector. In the provenance file, prompt.sha256 still identifies the v3 measurement input expected by that inspector. prompt.final_text_sha256 and prompt.body_sha256 identify the actual text and request. output.gemini_output_sha256 and output.sha256 identify the normalized package output. capture.raw_sha256 binds the original provider image separately. A surviving return retains the raw linkage in lineage.json and the three files under returned. Keep the capture itself alongside it.

The v3 inspector checks original artwork, lettering, controls and geometry on the normalized image. It checks Word pips, cost and rarity without stamping. It measures Lot slots, separators, group braces and both rewards. Any survivor stays on hold for exact print content, lettering and style comparison, all quality dimensions, independent human review, matched book and printed testing. A successful exit conveys no authority to spend, sign, publish, order or print.
