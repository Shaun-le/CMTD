# CMTD Prompts

This directory contains all prompts used in the CMTD framework and baselines.

| Key | Name | Method | Variables |
|-----|------|--------|-----------|
| `text_only` | Text-Only Baseline | text_only | `conversation` |
| `text_visual` | Text + Visual Baseline | text_visual | `conversation`, `facial_expression` |
| `visual_dot` | Visual + DoT Baseline | visual_dot | `conversation`, `facial_expression`, `distortion_taxonomy` |
| `visual_agent` | Visual Agent | CMTD | — |
| `trait_agent` | Personal Trait Agent | CMTD | — |
| `subjectivity_assessment` | Subjectivity Assessment Agent | CMTD | — |
| `contrastive_reasoning` | Contrastive Reasoning Agent | CMTD | — |
| `schema_analysis` | Schema Analysis Agent | CMTD | — |
| `distortion_detection` | Distortion Detection Agent | CMTD | — |
| `speech_agent` | Speech Agent | CMTD | — |
| `fusion_agent` | Fusion Agent | CMTD | `conversation`, `facial_expression`, `diagnosis_of_thought`, `distortion`, `traits`, `audio` |

---

For programmatic access, load `prompts.json`:

```python
import json
with open('prompts/prompts.json') as f:
    prompts = json.load(f)
template = prompts['fusion_agent']['template']
```
