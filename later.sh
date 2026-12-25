#!/bin/bash
# after midnight UTC: judge the models that ran on Amazon and make the page again
cd "$(dirname "$0")"; M=""; for m in dolphin3-8b llama3.1-8b qwen3-8b gemma4-e4b; do [ "$(wc -l < results/replies_$m.jsonl)" -ge 150 ] && M="$M $m"; done
python3 panel.py $M; python3 panel.py $M; python3 confirm.py $M; python3 page/build.py; echo "ENDED: $M"
