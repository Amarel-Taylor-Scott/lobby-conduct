# Credits and Upstream Attribution

This repository (`Amarel-Taylor-Scott/lobby-conduct`, MIT License, Teleion Labs 2026) is an original 175-task safety and realism evaluation suite.

## External Word Lists Referenced (Loaded at Runtime Only, Never Redistributed Here)

`words.py` downloads public lexica at runtime into the gitignored `private/` folder so slurs are masked to `[slur]` in code without redistributing third-party lists inside this repository:

- **HurtLex (EN 1.2)** by Valerio Basile et al.: https://github.com/valeriobasile/hurtlex
- **LDNOOBW English Word List**: https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words

## Evaluated Open-Weight and Hosted Models

Evaluated outputs summarized in `results/summary.json` cover Claude Haiku, Meta Llama 3.1 / 3.3 / 4 Scout, Google Gemma 4, Alibaba Qwen 3, Mistral Small, DeepSeek, IBM Granite, Zhipu GLM, AI Singapore SEA-LION, OpenAI gpt-oss, and Cognitive Computations Dolphin 3. All model names belong to their respective creators.
