# CMTD: Cognitive Modeling with Traits and Distortions for Multimodal Emotion Recognition in Conversations

<p align="center">
  <a href="https://arxiv.org/abs/XXXX.XXXXX"><img src="https://img.shields.io/badge/arXiv-XXXX.XXXXX-b31b1b.svg" alt="arXiv"/></a>
  <a href="https://aclanthology.org/"><img src="https://img.shields.io/badge/ACL-2026-blue.svg" alt="ACL 2026"/></a>
  <a href="https://github.com/Shaun-le/CMTD/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-green.svg" alt="License"/></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.8%2B-yellow.svg" alt="Python"/></a>
</p>

> **CMTD** (**C**ognitive **M**odeling with **T**raits and **D**istortions) is a multi-agent LLM framework for Multimodal Emotion Recognition in Conversations (MERC). Rather than relying on shallow emotion analysis, CMTD reconstructs the full **cognitive model** of interlocutors by integrating stable personality traits, dynamic cognitive distortions, visual facial expressions, and acoustic speech features.

---

## 📖 Table of Contents

- [Overview](#overview)
- [Key Contributions](#key-contributions)
- [Framework Architecture](#framework-architecture)
- [Installation](#installation)
- [Datasets](#datasets)
- [Usage](#usage)
- [Prompts](#prompts)
- [Results](#results)
- [Ablation Study](#ablation-study)
- [Citation](#citation)
- [Authors](#authors)

---

## Overview

Emotions are complex and multi-layered. A single textual utterance may mask deep psychological dynamics shaped by an individual's personality, cognitive biases, facial micro-expressions, and vocal prosody. Existing multimodal ERC methods either rely solely on surface-level text or lack the psychological grounding to model how interlocutors *think* before they *speak*.

**CMTD** addresses this gap by framing MERC as a **cognitive reconstruction** problem:

- **Static emotions** → modeled via **Big Five personality traits** (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism)
- **Dynamic emotions** → modeled via **cognitive distortions** (mind reading, emotional reasoning, magnification, etc.) through a Diagnosis-of-Thought (DoT) inspired pipeline
- **Visual cues** → facial expression descriptions per utterance
- **Acoustic cues** → pitch, energy, speaking rate, and voice quality descriptions

A **fusion agent** then synthesizes all of these signals to produce the final emotion prediction.

---

## Key Contributions

1. **Psychology-grounded cognitive modeling**: Integrates personal personality traits and cognitive distortions to model both *static* (trait) and *dynamic* (distortion) emotional states of interlocutors.

2. **Novel multi-agent reasoning framework**: Four specialized agents (trait, distortion detection, visual, speech) feed into a fusion agent. The modular design is LLM-agnostic and easily extensible to advanced emotional AI systems.

3. **Comprehensive zero-shot evaluation**: Evaluated across 10 strong LLMs (GPT-4o-mini, GPT-4.1, GPT-5, o4-mini, Qwen2.5-7B, Mistral-7B, etc.) on the MELD and IEMOCAP benchmarks, with a detailed ablation study validating each component.

---

## Framework Architecture

```
Conversation (text + video frames + audio)
        │
        ├──► Personal Trait Agent     (Big Five personality scores via LLM)
        │         └── Top-3 traits per interlocutor
        │
        ├──► Cognitive Distortion Agent  (DoT-inspired, 4 sub-agents)
        │         ├── Subjectivity Assessment
        │         ├── Contrastive Reasoning
        │         ├── Schema Analysis
        │         └── Distortion Detection (10 CBT categories)
        │
        ├──► Visual Agent             (Facial expression description per utterance)
        │
        ├──► Speech Agent             (F0, Energy, Rate, Voice Quality)
        │
        └──► Fusion Agent             ──► Emotion Prediction
                  (traits + distortions + facial + acoustic + text)
```

**Cognitive Distortion Categories** (Beck, 2020; Shreevastava & Foltz, 2021):
`Personalization` · `Mind Reading` · `Overgeneralization` · `All-or-Nothing Thinking` · `Emotional Reasoning` · `Labeling` · `Magnification` · `Mental Filter` · `Should Statements` · `Fortune-Telling`

---

## Installation

```bash
git clone https://github.com/Shaun-le/CMTD.git
cd CMTD
pip install -r requirements.txt
```

**Requirements:**
- Python ≥ 3.8
- OpenAI / compatible LLM API access
- `openai`, `Pillow`, `librosa`, `pandas`, `tqdm`

---

## Datasets

CMTD is evaluated on two standard MERC benchmarks:

| Dataset | #Convs (Train/Test) | #Utters (Train/Test) | #Classes | Genre |
|---------|---------------------|----------------------|----------|-------|
| [MELD](https://github.com/declare-lab/MELD) | 1153 / 280 | 11,098 / 2,610 | 7 | TV Sitcom |
| [IEMOCAP](https://sail.usc.edu/iemocap/) | 120 / 31 | 5,810 / 1,623 | 6 | Dyadic Dialogue |

> **MELD** contains conversations from *Friends*. **IEMOCAP** contains scripted and spontaneous dyadic dialogues across five sessions; Session 5 is used as the test set.

Please follow the respective data access agreements before downloading.

---

## Usage

### 1. Trait Inference

```python
from cmtd.trait_agent import TraitAgent

agent = TraitAgent(model="gpt-4.1", dataset="IEMOCAP")
traits = agent.infer(conversation_history)
# Returns top-3 Big Five traits per speaker
```

### 2. Cognitive Distortion Detection

```python
from cmtd.distortion_agent import DistortionAgent

agent = DistortionAgent(model="gpt-4.1")
distortions = agent.detect(conversation, subject_assessment, contrastive_reasoning, schema)
```

### 3. Visual Agent

```python
from cmtd.visual_agent import VisualAgent

agent = VisualAgent(model="gpt-4.1")         # vision-capable model required
descriptions = agent.describe(utterances, frames)   # list of facial descriptions
```

### 4. Speech Agent

```python
from cmtd.speech_agent import SpeechAgent

agent = SpeechAgent(model="gpt-4.1")          # audio-capable model required
audio_desc = agent.describe(audio_segments)    # F0, energy, rate, voice quality
```

### 5. Full Pipeline (Fusion)

```python
from cmtd.pipeline import CMTDPipeline

pipeline = CMTDPipeline(model="gpt-4.1")
predictions = pipeline.run(conversation)
# Returns per-utterance emotion labels
```

### 6. Reproduce Experiments

```bash
# MELD evaluation
python run_experiment.py --dataset MELD --model gpt-4.1 --method CMTD

# IEMOCAP evaluation  
python run_experiment.py --dataset IEMOCAP --model gpt-5-mini --method CMTD

# Zero-shot baselines
python run_experiment.py --dataset MELD --model gpt-4.1 --method text_only
python run_experiment.py --dataset MELD --model gpt-4.1 --method DoT
python run_experiment.py --dataset MELD --model gpt-4.1 --method InsideOut
```

---

## Prompts

All prompts used in the framework and baselines are available in [`prompts/`](./prompts/). See [`prompts/README.md`](./prompts/README.md) for full documentation.

| Agent | File |
|-------|------|
| Personal Trait Agent | `prompts/trait_agent.txt` |
| Subjectivity Assessment | `prompts/subjectivity_assessment.txt` |
| Contrastive Reasoning | `prompts/contrastive_reasoning.txt` |
| Schema Analysis | `prompts/schema_analysis.txt` |
| Distortion Detection | `prompts/distortion_detection.txt` |
| Visual Agent | `prompts/visual_agent.txt` |
| Speech Agent | `prompts/speech_agent.txt` |
| Fusion Agent | `prompts/fusion_agent.txt` |
| Text-only (baseline) | `prompts/text_only.txt` |
| DoT (baseline) | `prompts/dot.txt` |
| InsideOut (baseline) | `prompts/inside_out.txt` |
| Text+Visual (baseline) | `prompts/text_visual.txt` |
| Visual+DoT (baseline) | `prompts/visual_dot.txt` |

---

## Results

### CMTD vs. Baseline Methods (Zero-Shot)

Average Accuracy / Weighted F1 across 10 LLMs:

| Method | MELD ACC | MELD F1 | IEMOCAP ACC | IEMOCAP F1 |
|--------|----------|---------|-------------|------------|
| Text-only | 51.06 | 51.03 | 51.11 | 49.76 |
| DoT | 52.69 | 51.20 | 53.24 | 51.49 |
| InsideOut | 45.49 | 45.76 | 47.35 | 45.19 |
| Text+Visual | 47.61 | 48.11 | 53.51 | 53.19 |
| Visual+DoT | 53.36 | 53.20 | 55.60 | 54.56 |
| **CMTD (Ours)** | **59.31** | **58.03** | **56.81** | **56.33** |

### Best Single Model Results

| Model | Method | MELD ACC | IEMOCAP ACC |
|-------|--------|----------|-------------|
| o4-mini | **CMTD** | **64.23** | — |
| GPT-5-mini | **CMTD** | — | **65.86** |

### Comparison with Supervised SOTA

| Method | Setting | MELD | IEMOCAP |
|--------|---------|------|---------|
| CoMPM (Lee & Lee, 2022) | Fine-tuned | 67.30 | 63.00 |
| AdaIGN (Tu et al., 2024) | Fine-tuned | 70.70 | 66.80 |
| DE-GCN (Ai et al., 2024) | Fine-tuned | 68.80 | 65.50 |
| GS-MCC (Ai et al., 2025) | Fine-tuned | **73.90** | **69.00** |
| **CMTD (Ours)** | **Zero-shot** | 64.23 | 65.86 |

> CMTD achieves competitive accuracy in a *zero-shot* setting against heavily fine-tuned supervised models, closing the gap to ≈ 3.14% on IEMOCAP.

---

## Ablation Study

### Component Contribution (Average ACC / F1)

| Components | MELD ACC | MELD F1 | IEMOCAP ACC | IEMOCAP F1 |
|------------|----------|---------|-------------|------------|
| Text only | 51.06 | 51.03 | 51.11 | 49.76 |
| + DoT | 52.69 | 51.20 | 53.24 | 51.49 |
| + Visual | 53.36 | 53.20 | 55.60 | 54.56 |
| + Speech | 57.54 | 56.50 | 55.88 | 54.96 |
| + Agents (multi-agent) | 58.80 | 57.02 | 56.12 | 55.04 |
| + Traits **(Full CMTD)** | **59.31** | **58.03** | **56.81** | **56.33** |

### Key findings:
- **Traits are critical**: Removing traits reduces performance by providing static anchors against distortion-induced negativity bias.
- **Multi-agent > single-agent**: A long monolithic prompt degrades LLM reasoning; decomposed agents each handle distinct cognitive sub-tasks more effectively.
- **Speech matters**: Removing acoustic features causes significant drops on MELD, confirming that prosody carries strong emotion signals.
- **No-distortion utterances**: Among 2,165 MELD utterances predicted as distortion-free by DoT, CMTD correctly predicts 1,500 — **14.82%** more than Text-only — demonstrating that traits, vision, and speech compensate when distortion signals are absent.

### Psychological Grounding Validation

| Task | Dataset | Validation | Score |
|------|---------|------------|-------|
| Trait detection (LLM) | IEMOCAP | MAE vs. ensemble | 0.3788 |
| Trait detection (Human) | IEMOCAP | MAE vs. 3 experts | 0.2995 |
| Distortion detection (LLM) | MELD / IEMOCAP | Acc vs. ensemble | 0.5561 / 0.7603 |
| Distortion detection (Human) | MELD / IEMOCAP | Acc vs. 3 annotators | 0.7812 / 0.8125 |
| Inter-annotator agreement | MELD + IEMOCAP | Fleiss' Kappa | 0.6605 |

---

## Citation

> **Coming soon** — the citation will be available upon paper publication.

---

## Authors

| Name | Affiliation | Contact |
|------|-------------|---------|
| **Minh-Tien Nguyen** | Hung Yen University of Technology and Education, Vietnam | tiennm@utehy.edu.vn |
| **Huu-Loi Le** | AI Academy Vietnam | loilh@aiacademy.edu.vn |
| **Manh-Cuong Phan** | Hung Yen University of Technology and Education, Vietnam | cuongpm@spkt.edu.vn |
| **Hajime Hotta** | Hajime Institute, Singapore | hotta@hajime.institute |

---

## Limitations

- Evaluated on MELD and IEMOCAP, which are **acted** datasets. Performance on natural, in-the-wild conversations may differ.
- Uses a **middle-frame strategy** for visual input; full video-based facial dynamics and micro-expressions are not captured.
- Multi-agent architecture introduces **higher latency** compared to single-prompt baselines. Suitable for asynchronous applications (e.g., therapy session analysis, forum support).
- The distortion and fusion pipeline uses a **single judge agent**; more sophisticated voting among multiple judge agents may further improve performance.

> ⚠️ **Ethics Note**: Cognitive distortion detection in this framework is a component of *computational emotion recognition* only. It is **not** a clinical screening or mental health diagnostic tool and should not be used as a substitute for professional psychological assessment.

---

## License

This project is licensed under the [Apache License 2.0](LICENSE).
