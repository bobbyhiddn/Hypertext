"""Read-only input bridge from captured response bytes to v3 rejection checks.

This module neither submits a request nor infers authorization or authenticity
from a receipt. The only surviving outcome is a hold for independent review.
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from . import spacing_request as req

sr, sl, sp = req.sr, req.sl, req.sp
require = sr.require
CAPTURE = "hypertext/whole-face-capture/v1"
RAW_NAME = "response.json"
RECEIPT = "capture.json"


def _read(path, limit):
    p = req.plain(path)
    require(p.is_file() and 0 < p.stat().st_size <= limit, "missing or oversized capture")
    return p.read_bytes()


def _parse(data):
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=sr.unique)
    require(type(obj) is dict, "expected object")
    sr.json_text(obj)  # reject non-finite numbers
    sp.reject_flags(obj)
    return obj


def decode_response(response):
    """Exactly one complete image. No guessing among candidates, text or layers."""
    sl.require_model(response.get("modelVersion"))
    require(set(response) <= {"modelVersion", "candidates", "usageMetadata", "responseId",
                              "createTime", "promptFeedback"} and not response.get("promptFeedback"),
            "unexpected or blocked response")
    for label in ("responseId", "createTime"):
        if label in response:
            require(type(response[label]) is str and response[label].strip(), "response identifier")
    usage = response.get("usageMetadata", {})
    require(type(usage) is dict, "unexpected usage metadata")
    for name, value in usage.items():
        if name in {"promptTokensDetails", "candidatesTokensDetails", "cacheTokensDetails",
                    "toolUsePromptTokensDetails"}:
            require(type(value) is list and all(type(r) is dict and
                    set(r) == {"modality", "tokenCount"} and type(r["modality"]) is str and
                    type(r["tokenCount"]) is int and r["tokenCount"] >= 0 for r in value),
                    "unexpected token details")
        elif name == "trafficType":
            require(type(value) is str, "traffic type")
        else:
            require(name in {"promptTokenCount","candidatesTokenCount","totalTokenCount",
                             "thoughtsTokenCount","cachedContentTokenCount","toolUsePromptTokenCount"}
                    and type(value) is int and value >= 0, "unexpected usage field")
    choices = response.get("candidates")
    require(type(choices) is list and len(choices) == 1 and type(choices[0]) is dict,
            "require one candidate")
    c = choices[0]
    require(set(c) <= {"content", "finishReason", "index", "safetyRatings"}
            and c.get("finishReason") == "STOP" and type(c.get("index",0)) is int
            and c.get("index",0) == 0, "incomplete or blocked candidate")
    ratings = c.get("safetyRatings", [])
    require(type(ratings) is list and all(type(x) is dict and x.get("blocked", False) is False
            and set(x) <= {"category","probability","probabilityScore","severity","severityScore",
                           "blocked"} and all(type(v) in (str,float,int,bool) for v in x.values())
            for x in ratings), "blocked candidate")
    content = c.get("content")
    require(type(content) is dict and set(content) == {"role", "parts"}
            and content["role"] == "model", "wrong content role")
    parts = content["parts"]
    require(type(parts) is list and len(parts) == 1 and type(parts[0]) is dict
            and set(parts[0]) == {"inlineData"}, "one image part required")
    part = parts[0]["inlineData"]
    require(type(part) is dict and set(part) == {"mimeType", "data"}
            and part["mimeType"] == "image/png" and type(part["data"]) is str,
            "require original PNG")
    blob = base64.b64decode(part["data"], validate=True)
    require(bool(blob) and base64.b64encode(blob).decode("ascii") == part["data"],
            "malformed data")
    return blob


def preserve_scale(raw):
    """Use the package decoder only for an opaque, native or exact 2:3 PNG.

    The older 1696 x 2528 option would require unequal x/y scaling. Reject it
    before the shared decoder can resize the image or normalize the metadata.
    """
    ic = sr.image_contract
    with Image.open(io.BytesIO(raw)) as im:
        w, h = im.size
        require(im.format == "PNG" and im.mode == "RGB" and im.n_frames == 1
                and "transparency" not in im.info and im.getexif().get(274,1) == 1,
                "not one opaque upright RGB PNG")
        require((w,h) in (ic.EXPECTED_DIMENSIONS, ic.NANO_BANANA_3_2K)
                and 3*w == 2*h, "nonuniform or invalid dimensions")
    result, size = ic.decode_and_validate(raw, "image/png")
    require(size == (1024,1536) and ((w,h) != size or result == raw), "unexpected conversion")
    return result, (w,h)


def capture(folder, facts):
    """Only declared capture files. No caller paths in the receipt are followed."""
    require(facts["decision"] == "rehearsal-only", "negative space")
    require({p.name for p in req.plain(folder).iterdir()} == {RECEIPT, RAW_NAME},
            "unexpected capture files")
    header = _read(folder / RECEIPT, 16384)
    evidence = _parse(header)
    recorded = _read(folder / RAW_NAME, 48 * 1024 * 1024)
    response = _parse(recorded)
    expected = dict(contract=CAPTURE, model=facts["model"], attempts=1,
                    request_sha256=sl.sha_text(sr.json_text(facts)+"\n"),
                    body_sha256=facts["body_sha256"], prompt_sha256=facts["prompt_sha256"],
                    reference_sha256=[x["sha256"] for x in facts["media"]],
                    response_sha256=req.sha(recorded), no_fallback=True,
                    full_card_generation=True, postprocessed=False)
    fields = {"raw_sha256","raw_mime_type","raw_width","raw_height"}
    require(set(evidence) == set(expected) | fields and
            sr.json_text({k:evidence[k] for k in expected}) == sr.json_text(expected),
            "capture linkage or unexpected setting")
    raw = decode_response(response)
    require(req.sha(raw) == evidence["raw_sha256"] and evidence["raw_mime_type"] == "image/png",
            "raw image linkage")
    result, (w,h) = preserve_scale(raw)
    require(type(evidence["raw_width"]) is type(evidence["raw_height"]) is int
            and (w,h) == (evidence["raw_width"],evidence["raw_height"]), "raw dimensions")
    return result, dict(evidence, capture_sha256=req.sha(header), raw_bytes=len(raw),
                        usage_metadata=response.get("usageMetadata"), response_id=response.get("responseId"),
                        normalized_sha256=req.sha(result), normalized_bytes=len(result),
                        conversion="none" if (w,h)==(1024,1536) else "uniform-lanczos-2:3")


def _stage(dst, facts, refs, normalized, chain):
    """Build exactly the three files that v3 expects, inside temporary isolation.

    The legacy output keys are hashes of the package's normalized PNG. Preserve
    a separate hash of the original response image even when they coincide.
    """
    output = chain["normalized_sha256"]
    require(req.sha(normalized) == output, "normalized file drift")
    sr.image_contract.validate_request("2:3","2K")
    dst.mkdir()
    png = dst / "card_1024x1536.png"
    with png.open("xb") as f:
        f.write(normalized)
    sr.check_original(png, output)
    common = dict(model=facts["model"], reference_count=facts["reference_count"])
    generation = dict(common, status="success", width=1024, height=1536, mime_type="image/png",
                      attempts=chain["attempts"], output_sha256=output,
                      usage_metadata=chain["usage_metadata"],
                      source_mime_type=chain["raw_mime_type"], source_sha256=chain["raw_sha256"])
    sr.write(dst/"generation.json", sr.json_text(generation))
    settings = dict(common, mode="fix", full_card_generation=True, response_modalities=["IMAGE"],
                    image_size="2K", aspect_ratio="2:3", no_fallback=True)
    provenance = dict(
        contract="hypertext.full-card-generation-provenance/v1",
        target=facts["target"], recipe=facts["recipe"], settings=settings,
        reference_pack=refs, reference_pack_sha256=facts["reference_pack_sha256"],
        prompt=dict(sha256=facts["guide_sha256"], scope="v3 measurement input",
                    final_text_sha256=facts["prompt_sha256"], body_sha256=facts["body_sha256"]),
        output=dict(sha256=output, gemini_output_sha256=output,
                    digest_scope="normalized package PNG", raw_sha256=chain["raw_sha256"],
                    generation_metadata_sha256=sr.digest(dst/"generation.json")),
        archive=facts["archive"], adapter=req.VERSION, capture=chain)
    sp.reject_flags([generation, provenance])
    sr.write(dst/"generation-provenance.json", sr.json_text(provenance))


def inspect(edition, key, gain, request, inbound, output):
    request, inbound = (req.plain(Path(p).absolute()) for p in (request, inbound))
    output = req.fresh(output, (*edition.roots, request, inbound))
    with TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        facts, refs = edition.verify(request, key, gain, work)
        normalized, chain = capture(inbound, facts)
        stage, report = work/"returned", work/"review"
        _stage(stage, facts, refs, normalized, chain)
        hold = sp.inspect_return(*edition.roots, stage, key, gain, report)
        require(hold["approved"] is False and hold["released"] is False and
                hold["candidate_sha256"] == chain["normalized_sha256"] and
                hold["guide_sha256"] == facts["guide_sha256"] and
                hold["metadata_sha256"] == [sr.digest(stage/name) for name in
                                             ("generation.json","generation-provenance.json")],
                "invalid hold")
        # Rebind after inspection before exposing any files.
        require(edition.verify(request,key,gain,work) == (facts,refs), "request changed")
        require(capture(inbound,facts) == (normalized,chain), "capture changed")
        sr.verified(stage/"card_1024x1536.png",chain["normalized_sha256"])
        output.mkdir()
        stage.rename(output/"returned")
        report.rename(output/"review")
        sr.write(output/"lineage.json",sr.json_text(dict(
            contract=req.VERSION, original=facts["source_sha256"], capture=chain,
            id=key, gain=gain, approved=False, released=False, grade=None,
            authentication="File linkage only. Requires independent source and visual review.")))
        return hold
