#!/usr/bin/env python3
"""
prompts/save_prompts.py
-----------------------
Saves all CMTD prompts (agents + baselines) to individual .txt files
and generates a consolidated prompts.json for programmatic access.

Usage:
    python prompts/save_prompts.py [--output-dir prompts/]
"""

import json
import os
import argparse

# ---------------------------------------------------------------------------
# Prompt Definitions
# ---------------------------------------------------------------------------

PROMPTS = {

    # ── Baseline Methods ────────────────────────────────────────────────────

    "text_only": {
        "name": "Text-Only Baseline",
        "description": (
            "Identifies the primary emotion for each utterance using "
            "only the textual content of the conversation."
        ),
        "template": (
            "Based on the provided conversation, identify the primary emotion "
            "expressed for each utterance in the conversation.\n"
            "The conversation is as follows: {conversation}"
        ),
        "variables": ["conversation"],
        "method": "text_only",
    },

    "text_visual": {
        "name": "Text + Visual Baseline",
        "description": (
            "Single-agent baseline that combines facial expression descriptions "
            "with textual conversation content for emotion prediction."
        ),
        "template": (
            "Based on the provided conversation and the facial expression of each "
            "speaker when they speak, your task is identify the primary emotion "
            "expressed for each utterance in the conversation.\n"
            "The conversation is as follows: {conversation}\n"
            "Facial expression of each speaker in conversation: {facial_expression}"
        ),
        "variables": ["conversation", "facial_expression"],
        "method": "text_visual",
    },

    "visual_dot": {
        "name": "Visual + DoT Baseline",
        "description": (
            "Single-agent baseline combining visual features with Diagnosis-of-Thought "
            "(DoT) cognitive distortion analysis for emotion recognition."
        ),
        "template": (
            "Given a conversation, your task is to:\n"
            "1) Finish a few diagnostic thought questions to analyse the thought "
            "patterns of the participants.\n"
            "Then, based on the diagnosis of thought analysis, "
            "2) identify if there is cognitive distortion in the conversation;\n"
            "3) Recognise the specific types of the cognitive distortion.\n\n"
            "The conversation is as follows: {conversation}\n"
            "Facial expression of each speaker: {facial_expression}\n\n"
            "Here is the diagnose of thought questions:\n"
            "a) What is the situation? Find out the facts that are objective; "
            "what are the participants thinking or imagining? "
            "Find out the thoughts or opinions that are subjective.\n"
            "b) What makes the participants think the thought is true or not true? "
            "Find out the reasoning processes that support and do not support these thoughts.\n"
            "c) Why do the participants come up with such reasoning processes supporting the thought? "
            "What's the underlying cognition mode of it?\n\n"
            "Based on the diagnosis of thought, For each speech identify if there is cognitive "
            "distortion, specify the type of distortion.\n"
            "Here we consider the following common distortions: {distortion_taxonomy}"
        ),
        "variables": ["conversation", "facial_expression", "distortion_taxonomy"],
        "method": "visual_dot",
    },

    # ── CMTD Agent Prompts ──────────────────────────────────────────────────

    "visual_agent": {
        "name": "Visual Agent",
        "description": (
            "Describes the speaker's facial expression from an image captured "
            "at the moment of speaking, without interpreting the text content."
        ),
        "template": (
            "You will be given: (1) A spoken sentence, and (2) An image captured "
            "at the moment it was spoken.\n"
            "Your task: Analyse the speaker's facial expression in the image and provide "
            "a brief, precise description of their emotional or expressive state based "
            "solely on their facial cues, without interpreting the sentence content."
        ),
        "variables": [],
        "method": "CMTD",
    },

    "trait_agent": {
        "name": "Personal Trait Agent",
        "description": (
            "Elicits Big Five personality trait scores for each interlocutor "
            "using zero-shot LLM prompting based on their conversation history."
        ),
        "template": (
            "You are an expert psychologist specializing in personality analysis. "
            "Based on the Big Five Personality Traits model, you will evaluate the "
            "personality of two individuals — the speaker and the listener — based "
            "on their conversation in a given situation.\n\n"
            "Each response reflects different dimensions of personality traits. "
            "For each of the Big Five traits, consider the following facets:\n"
            "  Conscientiousness: order, dutifulness, achievement striving, self-discipline, deliberation.\n"
            "  Agreeableness: trust, straightforwardness, altruism, compliance, modesty, tendermindedness.\n"
            "  Neuroticism: anxiety, angry hostility, depression, self-consciousness, impulsiveness, vulnerability.\n"
            "  Openness: fantasy, aesthetics, values.\n"
            "  Extraversion: warmth, gregariousness, assertiveness, excitement-seeking.\n\n"
            "Instructions: Read the given situation and conversation carefully.\n"
            "Evaluate both the speaker and the listener based on their dialogue.\n"
            "For each person, assign a score between 1 (Very Low) and 5 (Very High) "
            "for each of the Big Five traits. Scores may be rounded to the nearest tenth (e.g., 3.5).\n\n"
            "1: Very Low   - The response shows little to no alignment with the trait's facets.\n"
            "2: Low        - The response shows weak alignment with the trait's facets.\n"
            "3: Moderate   - The response shows some alignment but not strongly.\n"
            "4: High       - The response strongly aligns with the trait's facets.\n"
            "5: Very High  - The response shows exceptional alignment with the trait's facets."
        ),
        "variables": [],
        "method": "CMTD",
    },

    "subjectivity_assessment": {
        "name": "Subjectivity Assessment Agent",
        "description": (
            "Step 1 of the Cognitive Distortion pipeline. Separates objective "
            "facts from subjective thoughts in each speaker's utterances."
        ),
        "template": (
            "What is the situation? Find out the facts that are objective; "
            "What is the speaker thinking or imagining? "
            "Find out the thoughts or opinions that are subjective."
        ),
        "variables": [],
        "method": "CMTD",
    },

    "contrastive_reasoning": {
        "name": "Contrastive Reasoning Agent",
        "description": (
            "Step 2 of the Cognitive Distortion pipeline. Generates both "
            "supporting and contradicting reasoning paths for each subjective thought."
        ),
        "template": (
            "What makes the speaker think the thought is true or not true? "
            "Find out the reasoning processes that support and do not support these thoughts."
        ),
        "variables": [],
        "method": "CMTD",
    },

    "schema_analysis": {
        "name": "Schema Analysis Agent",
        "description": (
            "Step 3 of the Cognitive Distortion pipeline. Uncovers the underlying "
            "cognitive schemas that drive the speaker's reasoning patterns."
        ),
        "template": (
            "Why does the speaker come up with such reasoning process supporting the thought? "
            "What's the underlying cognition mode of it?"
        ),
        "variables": [],
        "method": "CMTD",
    },

    "distortion_detection": {
        "name": "Distortion Detection Agent",
        "description": (
            "Step 4 of the Cognitive Distortion pipeline. Identifies the type of "
            "cognitive distortion per utterance using information from the three "
            "preceding agents. Uses 10 CBT distortion categories."
        ),
        "template": (
            "Given a conversation, and the diagnosis of thoughts of the speakers "
            "in the conversation, your task is to:\n"
            "1) Finish a few diagnostic thought questions to analyse the thought "
            "patterns of the participants.\n"
            "Then, based on the diagnosis of thought analysis, "
            "2) identify if there is cognitive distortion in the conversation;\n"
            "3) Recognise the specific types of the cognitive distortion.\n\n"
            "Distortion categories: Personalization, Mind Reading, Overgeneralization, "
            "All-or-Nothing Thinking, Emotional Reasoning, Labeling, Magnification, "
            "Mental Filter, Should Statements, Fortune-Telling."
        ),
        "variables": [],
        "method": "CMTD",
    },

    "speech_agent": {
        "name": "Speech Agent",
        "description": (
            "Generates a natural language description of four acoustic features "
            "from an audio segment: fundamental frequency (F0), loudness/energy, "
            "speaking rate & pauses, and voice quality."
        ),
        "template": (
            "You are an expert in acoustic signal analysis. I will provide you with an audio input.\n"
            "Your task is to extract and return the following speech-related acoustic features "
            "from the audio:\n\n"
            "1. Fundamental Frequency (F0): Describe the pitch characteristics of the voice across "
            "the entire audio. Note whether the pitch sounds high or low, how stable or fluctuating "
            "it is, any significant rises or falls in pitch contour, and how these patterns may "
            "reflect emotional tension, calmness, enthusiasm, or other affective cues.\n\n"
            "2. Loudness / Energy: Describe the perceived loudness and vocal energy. Indicate whether "
            "the voice sounds strong, soft, steady, or variable, and comment on shifts in intensity "
            "that may signal emotional states such as excitement, anger, fatigue, or resignation.\n\n"
            "3. Speaking Rate and Pauses: Describe the overall pace of speech and the use of pauses. "
            "Note whether the delivery feels fast, slow, or controlled; whether pauses seem frequent, "
            "hesitant, or purposeful; and explain how these pacing features might relate to emotions "
            "such as anxiety, confidence, sadness, or thoughtfulness.\n\n"
            "4. Voice Quality Features: Describe the overall voice quality without using technical "
            "measurements. Comment on whether the voice sounds breathy, strained, hoarse, rough, "
            "tight, smooth, or clear. Highlight fluctuations or irregularities and interpret how "
            "these qualities might reflect emotional states such as stress, frustration, calmness, "
            "or vulnerability."
        ),
        "variables": [],
        "method": "CMTD",
    },

    "fusion_agent": {
        "name": "Fusion Agent",
        "description": (
            "The final CMTD agent. Synthesizes outputs from the trait, distortion, "
            "visual, and speech agents together with the raw conversation text to "
            "predict the primary emotion of each utterance."
        ),
        "template": (
            "Below is a conversation between multiple participants, along with "
            "corresponding analysis: {conversation}\n\n"
            "Facial expression of each speaker: {facial_expression}\n\n"
            "The diagnosis of thought: {diagnosis_of_thought}\n\n"
            "The cognitive distortion of each speaker: {distortion}\n\n"
            "The personality traits: {traits}\n\n"
            "The analysis of speech for each speaker is as follows: {audio}\n\n"
            "Based on the above analysis, your task is to identify the primary "
            "emotion of each utterance."
        ),
        "variables": [
            "conversation",
            "facial_expression",
            "diagnosis_of_thought",
            "distortion",
            "traits",
            "audio",
        ],
        "method": "CMTD",
    },
}

# ---------------------------------------------------------------------------
# Save Functions
# ---------------------------------------------------------------------------

def save_prompts(output_dir: str = "prompts") -> None:
    """Save each prompt to an individual .txt file and a consolidated .json."""
    os.makedirs(output_dir, exist_ok=True)

    for key, prompt in PROMPTS.items():
        # ── Save individual .txt file ──────────────────────────────────────
        txt_path = os.path.join(output_dir, f"{key}.txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(f"# {prompt['name']}\n")
            f.write(f"# Method : {prompt['method']}\n")
            f.write(f"# Variables: {', '.join(prompt['variables']) or 'None'}\n")
            f.write("#\n")
            f.write(f"# Description:\n# {prompt['description']}\n")
            f.write("\n" + "=" * 72 + "\n\n")
            f.write(prompt["template"])
        print(f"  [saved] {txt_path}")

    # ── Save consolidated JSON ─────────────────────────────────────────────
    json_path = os.path.join(output_dir, "prompts.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(PROMPTS, f, indent=2, ensure_ascii=False)
    print(f"  [saved] {json_path}")

    # ── Save prompts/README.md index ───────────────────────────────────────
    readme_path = os.path.join(output_dir, "README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("# CMTD Prompts\n\n")
        f.write(
            "This directory contains all prompts used in the CMTD framework and baselines.\n\n"
        )
        f.write("| Key | Name | Method | Variables |\n")
        f.write("|-----|------|--------|-----------|\n")
        for key, p in PROMPTS.items():
            vars_str = ", ".join(f"`{v}`" for v in p["variables"]) if p["variables"] else "—"
            f.write(f"| `{key}` | {p['name']} | {p['method']} | {vars_str} |\n")
        f.write("\n---\n\n")
        f.write(
            "For programmatic access, load `prompts.json`:\n\n"
            "```python\n"
            "import json\n"
            "with open('prompts/prompts.json') as f:\n"
            "    prompts = json.load(f)\n"
            "template = prompts['fusion_agent']['template']\n"
            "```\n"
        )
    print(f"  [saved] {readme_path}")


# ---------------------------------------------------------------------------
# Loader Utility
# ---------------------------------------------------------------------------

def load_prompt(key: str, output_dir: str = "prompts", **kwargs) -> str:
    """
    Load a prompt by key and optionally fill in template variables.

    Args:
        key: Prompt key (e.g. 'fusion_agent', 'trait_agent').
        output_dir: Directory containing prompts.json.
        **kwargs: Variable substitutions for the template (e.g. conversation=...).

    Returns:
        The formatted prompt string.
    """
    json_path = os.path.join(output_dir, "prompts.json")
    if not os.path.exists(json_path):
        raise FileNotFoundError(
            f"prompts.json not found at {json_path}. "
            "Run `python prompts/save_prompts.py` first."
        )
    with open(json_path, encoding="utf-8") as f:
        prompts = json.load(f)
    if key not in prompts:
        raise KeyError(f"Prompt key '{key}' not found. Available: {list(prompts.keys())}")
    template = prompts[key]["template"]
    if kwargs:
        template = template.format(**kwargs)
    return template


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Save CMTD prompts to disk.")
    parser.add_argument(
        "--output-dir",
        default="prompts",
        help="Directory to save prompt files (default: prompts/)",
    )
    args = parser.parse_args()

    print(f"\nSaving {len(PROMPTS)} prompts to '{args.output_dir}/'...\n")
    save_prompts(args.output_dir)
    print(f"\nDone! {len(PROMPTS)} prompts saved.\n")

    # ── Quick demo ──────────────────────────────────────────────────────────
    print("─" * 50)
    print("Demo: loading fusion_agent prompt with dummy variables\n")
    filled = load_prompt(
        "fusion_agent",
        output_dir=args.output_dir,
        conversation="[Sample conversation]",
        facial_expression="[Facial descriptions]",
        diagnosis_of_thought="[DoT output]",
        distortion="[Distortion labels]",
        traits="[Big Five scores]",
        audio="[Acoustic descriptions]",
    )
    print(filled[:500], "...\n")
