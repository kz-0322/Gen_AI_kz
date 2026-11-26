"""LLM Providers supporting Hosted OpenAI/Ollama, Local Qwen/Llama, and Extractive Fallback."""

import re
from typing import Optional

import httpx

from src.providers.base import LLMProvider


class ExtractiveTemplateLLM(LLMProvider):
    """Deterministic, CPU-friendly extractive grounded response generator.

    Extracts answers directly from the provided evidence context while adhering to
    strict grounded agricultural guidance rules, source citations, and spoken phrasing.
    """

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 512,
    ) -> str:
        # Check if the prompt contains context documents
        # Extract question and evidence from standard prompt structure
        context_match = re.search(r"<context>(.*?)</context>", prompt, re.DOTALL | re.IGNORECASE)
        question_match = re.search(r"<question>(.*?)</question>", prompt, re.DOTALL | re.IGNORECASE)

        context_text = context_match.group(1).strip() if context_match else ""
        question_text = question_match.group(1).strip() if question_match else prompt

        if not context_text or "NO_RELEVANT_EVIDENCE" in context_text:
            return (
                "मुझे आपकी इस समस्या के बारे में हमारे प्रमाणित कृषि दस्तावेजों में कोई जानकारी नहीं मिली। "
                "कृपया विस्तृत सलाह के लिए किसान कॉल सेंटर के टोल-फ्री नंबर 1800-180-1551 पर संपर्क करें।"
            )

        # Split context into passages
        passages = [p.strip() for p in context_text.split("\n\n") if p.strip()]
        if not passages:
            passages = [context_text]

        # Extract source metadata if present (e.g., [स्रोत: ICAR-CICR])
        source_match = re.search(r"\[(स्रोत|Source|प्रकाशक): (.*?)\]", context_text)
        source_name = source_match.group(2).strip() if source_match else "ICAR प्रमाणित दस्तावेज"

        # Look for direct answers based on question keywords
        q_lower = question_text.lower()
        selected_sentences = []

        # Find best matching passage
        for p in passages:
            sentences = [s.strip() for s in re.split(r"[।\.\n]", p) if len(s.strip()) > 10]
            for s in sentences:
                s_lower = s.lower()
                # Check for query keyword overlap
                match_count = sum(1 for w in q_lower.split() if len(w) > 3 and w in s_lower)
                if match_count > 0:
                    selected_sentences.append(s)

        if not selected_sentences:
            # Fallback to the first 2 clear sentences of the first passage
            first_p = passages[0]
            sentences = [s.strip() for s in re.split(r"[।\.\n]", first_p) if len(s.strip()) > 10]
            selected_sentences = sentences[:2]

        answer_body = "। ".join(selected_sentences[:3])
        if not answer_body.endswith("।") and not answer_body.endswith("."):
            answer_body += "।"

        return f"{answer_body} [स्रोत: {source_name}]"


class HostedOpenAILLM(LLMProvider):
    """Wrapper for OpenAI-compatible LLM endpoints (Ollama, vLLM, OpenRouter, etc.)."""

    def __init__(
        self,
        api_base: str = "http://localhost:11434/v1",
        api_key: str = "mock-key",
        model: str = "qwen2.5-1.5b-instruct",
    ):
        self.api_base = api_base.rstrip("/")
        self.api_key = api_key
        self.model = model

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 512,
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                res = client.post(f"{self.api_base}/chat/completions", headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()
                return data["choices"][0]["message"]["content"].strip()
        except Exception:
            # Fall back to extractive template if network / local Ollama is not ready
            fallback = ExtractiveTemplateLLM()
            return fallback.generate(prompt, system_prompt, temperature, max_tokens)


def get_llm(
    provider_name: str = "mock",
    demo_mode: bool = True,
    api_base: str = "http://localhost:11434/v1",
    api_key: str = "mock-key",
    model: str = "qwen2.5-1.5b-instruct",
) -> LLMProvider:
    """Factory function for LLM provider."""
    if demo_mode or provider_name.lower() in ("mock", "extractive"):
        return ExtractiveTemplateLLM()
    elif provider_name.lower() in ("openai", "ollama", "qwen", "hosted"):
        return HostedOpenAILLM(api_base=api_base, api_key=api_key, model=model)
    return ExtractiveTemplateLLM()
