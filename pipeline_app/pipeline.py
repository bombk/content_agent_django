"""
Three-stage LangGraph content pipeline:

    raw_input --> [editor] --> [scriptwriter] --> [translator] --> final_output

Stage 1 (editor):       cleans up grammar/typos/tone of the raw text.
Stage 2 (scriptwriter):  turns the clean text into a punchy YouTube-style script.
Stage 3 (translator):    localizes the script into natural, code-switched Nepali
                          (the way a Nepali tech educator actually speaks on stream).

This module is framework-agnostic — it doesn't import anything from Django —
so it can be unit tested or reused outside the web app. Django settings.py
is the only place that reads the GROQ_API_KEY / GROQ_MODEL env vars, and
those are passed in explicitly here to keep this module decoupled.
"""

from __future__ import annotations

import logging
from typing import TypedDict

from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

logger = logging.getLogger(__name__)


class PipelineState(TypedDict):
    raw_input: str
    edited_text: str
    script_text: str
    final_output: str


def _build_llm(api_key: str, model: str, temperature: float = 0.7) -> ChatGroq:
    return ChatGroq(model=model, temperature=temperature, groq_api_key=api_key)


def _editor_node(llm: ChatGroq):
    def node(state: PipelineState) -> dict:
        logger.info("[Stage 1] Editor node running")
        prompt = (
            "You are an expert copyeditor. Clean up the following raw text. "
            "Fix any grammatical errors and spelling mistakes, and smooth out the "
            "transitions and flow, while keeping the core message intact. "
            "Return only the edited text.\n\n"
            f"Text:\n{state['raw_input']}"
        )
        response = llm.invoke(prompt)
        return {"edited_text": response.content.strip()}

    return node


def _scriptwriter_node(llm: ChatGroq):
    def node(state: PipelineState) -> dict:
        logger.info("[Stage 2] Scriptwriter node running")
        prompt = (
            "You are a charismatic YouTube content creator. Take this edited text "
            "and transform it into a highly engaging, punchy, conversational video "
            "script/hook. Make it sound like a real person speaking passionately. "
            "Return only the script content.\n\n"
            f"Edited Text:\n{state['edited_text']}"
        )
        response = llm.invoke(prompt)
        return {"script_text": response.content.strip()}

    return node


def _translator_node(llm: ChatGroq):
    def node(state: PipelineState) -> dict:
        logger.info("[Stage 3] Nepali translator node running")
        prompt = (
            "You are an expert content localizer for the Nepali market. Take the "
            "following script and convert it into natural, flowing Nepali. Do not "
            "simply translate it sentence by sentence or repeat information. "
            "Code-switch comfortably between Nepali and English the way a Nepali "
            "tech educator would speak naturally on a livestream (keep technical "
            "English terms where a real speaker would). "
            "Return only the final Nepali/Nepglish text.\n\n"
            f"Script:\n{state['script_text']}"
        )
        response = llm.invoke(prompt)
        return {"final_output": response.content.strip()}

    return node


def build_graph(api_key: str, model: str, temperature: float = 0.7):
    """Compile and return the LangGraph pipeline app."""
    llm = _build_llm(api_key=api_key, model=model, temperature=temperature)

    graph = StateGraph(PipelineState)
    graph.add_node("editor", _editor_node(llm))
    graph.add_node("scriptwriter", _scriptwriter_node(llm))
    graph.add_node("translator", _translator_node(llm))

    graph.add_edge(START, "editor")
    graph.add_edge("editor", "scriptwriter")
    graph.add_edge("scriptwriter", "translator")
    graph.add_edge("translator", END)

    return graph.compile()


def run_pipeline(raw_input: str, api_key: str, model: str, temperature: float = 0.7) -> PipelineState:
    """Run the full pipeline on a piece of raw text and return the final state."""
    app = build_graph(api_key=api_key, model=model, temperature=temperature)
    result = app.invoke({"raw_input": raw_input})
    return result
