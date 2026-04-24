from transformers import pipeline
import torch

_llm_pipeline = None


def load_llm():
    global _llm_pipeline

    if _llm_pipeline is None:
        device = 0 if torch.cuda.is_available() else -1

        _llm_pipeline = pipeline(
            "text-generation",
            model="distilgpt2",
            device=device,
        )

    return _llm_pipeline


def generate_response(text: str):
    generator = load_llm()

    output = generator(
        text,
        max_new_tokens=60,
        do_sample=True,
        temperature=0.7,
        pad_token_id=50256,
    )

    return {
        "agent": "LLM Agent",
        "model": "distilgpt2",
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "input": text,
        "response": output[0]["generated_text"],
    }