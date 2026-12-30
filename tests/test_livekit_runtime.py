import asyncio
import os
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
from agent_wizard import build


class LiveKitRuntime(unittest.TestCase):
    def test_generated_worker_and_startup(self):
        from livekit.agents import AgentSession

        profile = dict(id="probe", name="Lina", address="du", persona="Beraterin",
                       style="freundlich", product="Testprodukt", goal="Beratung",
                       knowledge="Beispielwissen", stt="deepgram/nova-3",
                       llm="openai/gpt-4o-mini", tts="cartesia/sonic-3:test")
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
            "LIVEKIT_URL": "wss://example.invalid", "LIVEKIT_API_KEY": "test",
            "LIVEKIT_API_SECRET": "offline-test-secret-for-runtime-probe",
        }):
            worker = runpy.run_path(str(build(Path(tmp), profile) / "agent.py"))
            async def check():
                session = worker["session"]()
                self.assertIsInstance(session, AgentSession)
                entry = worker["entrypoint"]
                ctx = AsyncMock()
                with patch.dict(entry.__globals__, session=lambda: session), \
                     patch.object(session, "start", new_callable=AsyncMock) as start, \
                     patch.object(session, "generate_reply") as greet:
                    await entry(ctx)
                    start.assert_awaited_once()
                    self.assertIs(start.await_args.kwargs["room"], ctx.room)
                    self.assertIn("Beispielwissen", start.await_args.kwargs["agent"].instructions)
                    ctx.connect.assert_awaited_once()
                    greet.assert_called_once()
            asyncio.run(check())
