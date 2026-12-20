"""
VoiceStudio Client & Local Provider for Video Orchestrator
Connects to debpalash/VoiceStudio running locally at http://127.0.0.1:3900.
Enables 100% free, self-hosted voice cloning, voice design, and expressive speech.
"""

import httpx
import asyncio
from pathlib import Path
import os
import sys
import json

VOICESTUDIO_BASE_URL = os.environ.get("VOICESTUDIO_URL", "http://127.0.0.1:3900")

class VoiceStudioClient:
    def __init__(self, base_url: str = VOICESTUDIO_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.api_key = os.environ.get("VOICESTUDIO_API_KEY", "")

    def _headers(self):
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["Authorization"] = f"Bearer {self.api_key}"
        return h

    async def is_available(self) -> bool:
        """Check if local VoiceStudio backend is running and reachable."""
        try:
            async with httpx.AsyncClient(timeout=1.5) as client:
                res = await client.get(f"{self.base_url}/.well-known/voicestudio-speech")
                if res.status_code == 200:
                    return True
                # Fallback to health endpoint
                res = await client.get(f"{self.base_url}/health")
                return res.status_code in (200, 404)
        except Exception:
            return False

    async def list_voices(self):
        """List available local voices and cloned profiles."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.get(f"{self.base_url}/v1/voices", headers=self._headers())
                if res.status_code == 200:
                    return res.json().get("voices", [])
        except Exception:
            pass
        return []

    async def clone_voice(self, name: str, audio_path: Path) -> str:
        """Clone a voice from reference audio file. Returns profile_id."""
        if not audio_path.exists():
            raise FileNotFoundError(f"Reference audio not found: {audio_path}")
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            with open(audio_path, "rb") as f:
                files = {"file": (audio_path.name, f, "audio/wav")}
                data = {"name": name}
                res = await client.post(
                    f"{self.base_url}/v1/voices/clone",
                    files=files,
                    data=data,
                    headers={"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
                )
                res.raise_for_status()
                return res.json().get("profile_id", name)

    async def synthesize(self, text: str, voice: str, out_path: Path, format: str = "wav") -> bool:
        """Synthesize text to audio using VoiceStudio."""
        payload = {
            "input": text,
            "text": text,
            "voice": voice,
            "profile_id": voice,
            "response_format": format
        }
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                res = await client.post(
                    f"{self.base_url}/v1/audio/speech",
                    json=payload,
                    headers=self._headers()
                )
                if res.status_code == 200:
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(res.content)
                    return True
        except Exception as e:
            print(f"[VoiceStudio] Synthesis error: {e}")
        return False

# Quick CLI test & discovery tool
if __name__ == "__main__":
    client = VoiceStudioClient()
    available = asyncio.run(client.is_available())
    print("==================================================")
    print("VoiceStudio Local Service Status")
    print("==================================================")
    print(f"Endpoint: {client.base_url}")
    print(f"Status:   {'ONLINE' if available else 'OFFLINE (Install & launch VoiceStudio to enable)'}")
    if available:
        voices = asyncio.run(client.list_voices())
        print(f"Voices found: {len(voices)}")
        for v in voices[:5]:
            print(f"  - {v.get('name', 'Voice')} ({v.get('profile_id', '')})")
    else:
        print("\nTo start VoiceStudio:")
        print("  1. Download: https://github.com/debpalash/VoiceStudio/releases/latest")
        print("  2. Run VoiceStudio desktop app or run backend on port 3900")
        print("  3. Orchestrator will automatically detect and switch to VoiceStudio!")
    print("==================================================")
