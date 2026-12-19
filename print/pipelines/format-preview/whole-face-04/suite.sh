set -e -o pipefail
source /home/cap/deliveries/hypertext/format-preview/whole-face-04/env.sh
"$PY" -B tools/verify_template_package.py
nice -n 19 "$PY" -B -m pytest -p no:cacheprovider -q --tb=short \
 package/tests/test_{spacing_receipt,spacing_request,spacing_precision,spacing_limits,spacing_review}.py \
 package/tests/test_{babel_template_matrix,template_package_persistence,reference_pack_contract}.py \
 package/tests/test_{cost_indicator_visual_gate,lot_contract,lot_patterns,rarity_chip_gate}.py \
 package/tests/test_{stat_pip_visual_gate,tgc_frame_fit,visual_descriptors}.py \
 package/tests/test_gemini_image_contracts.py::ConfigurationTests \
 --deselect=package/tests/test_visual_descriptors.py::test_real_generation_keeps_deterministic_watermark_as_post_processing
