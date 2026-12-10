cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting
for id in RunningforCade TheHeritageFightersOfLouisiana; do
  venv/bin/python -I tools/spk_seg.py dl/ia/$id.mp3 seg/$id.json > seg/$id.log 2>&1
  venv/bin/python -I tools/emb3.py dl/ia/$id.mp3 seg/$id.npz models/nemo_en_titanet_large.onnx seg/${id}_tn.npz >> seg/$id.log 2>&1 &
done
wait
echo ALLDONE >> seg/run_more.log
