import asyncio
import os
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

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

    def test_conversation_roles_and_build_contents(self):
        profile = dict(id="probe", name="Lina", address="du", persona="Beratung",
                       style="freundlich", product="Beispiel", goal="Beratung", knowledge="Testwissen",
                       stt="deepgram/nova-3", llm="openai/gpt-4o-mini", tts="cartesia/sonic-3:test")
        with tempfile.TemporaryDirectory() as tmp:
            for role, situation in [("verkauf", "kaufsignal"), ("support", "problem_klar"),
                                    ("recruiting", None), ("aus", None)]:
                with self.subTest(role=role):
                    data = dict(profile, gespraechsrolle=role)
                    target = build(Path(tmp), data)
                    self.assertEqual(bool(list(target.glob("*.whl"))), role != "aus")
                    mod = runpy.run_path(str(target / "agent.py"))
                    agent = mod["make_agent"](data)
                    self.assertEqual(len(agent.tools), int(role != "aus"))
                    self.assertIn("Testwissen", agent.instructions)
                    if situation:
                        tool = agent.tools[0]
                        fn = getattr(tool, "__wrapped__", tool)
                        result = asyncio.run(fn(None, situation, "hoch", "synthetischer Test"))
                        self.assertTrue(result)
                        self.assertIn(situation, agent.instructions)

    def test_worker_uses_base_instructions_for_damaged_optional_role(self):
        profile = dict(id="probe", name="Lina", address="du", persona="Beratung",
                       style="freundlich", product="Beispiel", goal="Beratung", knowledge="Testwissen",
                       stt="deepgram/nova-3", llm="openai/gpt-4o-mini", tts="cartesia/sonic-3:test")
        with tempfile.TemporaryDirectory() as tmp:
            worker = runpy.run_path(str(build(Path(tmp), profile) / "agent.py"))
            entry = worker["entrypoint"]
            inputs = [
                ({"gespraechsrolle": "unbekannt"}, None), ({"gespraechsrolle": None}, None),
                ({"gespraechsrolle": []}, None), ({"gespraechsrolle": "individuell"}, None),
                ({"gespraechsrolle": "individuell", "hormonprofil_toml": "["}, None),
                ({"gespraechsrolle": "individuell", "hormonprofil_toml": "[meta]"}, None),
                ({"gespraechsrolle": "verkauf"}, FileNotFoundError("Profilressource fehlt")),
                ({"gespraechsrolle": "support"}, ValueError("Ungültiger Profilwert")),
                ({"gespraechsrolle": "recruiting"}, RuntimeError("Adapter nicht verfügbar")),
            ]
            for data, failure in inputs:
                context = AsyncMock()
                voice = Mock(start=AsyncMock())
                with (self.subTest(data=data), self.assertLogs(level="WARNING"),
                      patch.dict(entry.__globals__, profile=dict(profile, **data), session=lambda: voice),
                      patch("voice_hormones.install", side_effect=failure) as install):
                    asyncio.run(entry(context))
                    if failure:
                        install.assert_called_once()
                    else:
                        install.assert_not_called()
                    voice.start.assert_awaited_once()
                    context.connect.assert_awaited_once()
                    voice.generate_reply.assert_called_once()
                    agent = voice.start.await_args.kwargs["agent"]
                    self.assertIn("Testwissen", agent.instructions)
                    self.assertEqual(len(agent.tools), 0)
