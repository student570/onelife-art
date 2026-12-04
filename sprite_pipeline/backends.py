from __future__ import annotations

import base64
import json
import os
import shutil
import urllib.request
from pathlib import Path
from typing import Optional


STYLE_BIBLE = (
    "Modern high-saturation vector hand-drawn 2D indie game art style. "
    "Crisp colored dark-brown outlines (#422010, never pure black), "
    "vibrant saturated colors, clean 2-step cel shading with consistent top-left warm lighting, "
    "flat pure solid #FFFFFF white background, zero text, zero UI, zero drop shadow."
)


def build_sprite_prompt(item: dict) -> str:
    tag = item.get("tag", "game prop")
    parts = [
        f"Redraw the exact 2D game sprite '{tag}' from the FIRST reference image (original sprite) "
        f"using the art style of the LAST reference image (style anchor).",
        STYLE_BIBLE,
        "STRICTLY preserve the exact silhouette, orientation, proportions, and pixel placement of the original sprite "
        "so it aligns seamlessly when reassembled in the game engine.",
    ]
    if item.get("is_tinted"):
        parts.append(
            "IMPORTANT: Fill the object with clean neutral bright white and subtle light-gray 2-step cel shading "
            "(NO hue/color saturation), because the game engine dynamically tints this sprite at runtime."
        )
    elif item.get("multiplicative"):
        parts.append(
            "IMPORTANT: This is a multiplicative overlay sprite. Keep empty areas pure #FFFFFF white and draw "
            "only dark colored-brown linework/shading."
        )
    return " ".join(parts)


class ImageBackend:
    def redraw(
        self,
        orig_path: Path,
        context_path: Optional[Path],
        style_anchor_path: Optional[Path],
        prompt: str,
        out_path: Path,
    ) -> Path:
        raise NotImplementedError


class DryRunBackend(ImageBackend):
    """Copies original image as candidate to validate full pipeline & QA without API cost."""
    def redraw(self, orig_path, context_path, style_anchor_path, prompt, out_path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig_path, out_path)
        return out_path


class GeminiImageBackend(ImageBackend):
    """Calls Gemini Image Generation / Editing REST API with multi-image img2img references."""
    def __init__(self, model: str = "gemini-2.5-flash-image"):
        self.api_key = os.environ.get("GEMINI_API_KEY", "")
        if not self.api_key:
            raise RuntimeError("Missing GEMINI_API_KEY environment variable")
        self.model = model

    def _inline_part(self, p: Path) -> dict:
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
        return {
            "inline_data": {
                "mime_type": mime,
                "data": base64.b64encode(p.read_bytes()).decode("ascii"),
            }
        }

    def redraw(self, orig_path, context_path, style_anchor_path, prompt, out_path) -> Path:
        parts = [self._inline_part(orig_path)]
        if context_path and context_path.exists():
            parts.append(self._inline_part(context_path))
        if style_anchor_path and style_anchor_path.exists():
            parts.append(self._inline_part(style_anchor_path))
        parts.append({"text": prompt})

        payload = {
            "contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"]},
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        for cand in data.get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(base64.b64decode(inline["data"]))
                    return out_path
        raise RuntimeError(f"No image returned by Gemini API: {str(data)[:300]}")


class OpenAIImageBackend(ImageBackend):
    """Calls OpenAI Images Edits API (gpt-image-1) with original sprite + style anchor."""
    def __init__(self, model: str = "gpt-image-1"):
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        if not self.api_key:
            raise RuntimeError("Missing OPENAI_API_KEY environment variable")
        self.model = model

    def redraw(self, orig_path, context_path, style_anchor_path, prompt, out_path) -> Path:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("Install `openai` package to use OpenAIImageBackend") from exc
        client = OpenAI(api_key=self.api_key)
        files = [open(orig_path, "rb")]
        if style_anchor_path and style_anchor_path.exists():
            files.append(open(style_anchor_path, "rb"))
        try:
            res = client.images.edit(model=self.model, image=files, prompt=prompt, size="1024x1024")
            b64 = res.data[0].b64_json
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(base64.b64decode(b64))
            return out_path
        finally:
            for f in files:
                f.close()


def create_backend(name: str, model: Optional[str] = None) -> ImageBackend:
    if name == "dryrun":
        return DryRunBackend()
    if name == "gemini":
        return GeminiImageBackend(model=model or "gemini-2.5-flash-image")
    if name == "openai":
        return OpenAIImageBackend(model=model or "gpt-image-1")
    raise ValueError(f"Unknown backend: {name} (choose: dryrun, gemini, openai)")
