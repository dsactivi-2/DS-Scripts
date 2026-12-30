"""LiveKit Cloud worker. Profile, knowledge and runtime are versioned together."""

import json
from pathlib import Path
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli
from livekit.plugins import silero

profile = json.loads(Path(__file__).with_name("profile.json").read_text())
server = AgentServer()


def instructions(p):
    return (
        f"Du bist {p['name']}. Persona: {p['persona']}. "
        f"Sprich Deutsch und verwende konsequent die Anrede {p['address']}. "
        f"Stil: {p['style']}. Produkt: {p['product']}. Gesprächsziel: {p['goal']}. "
        "Weise dich als KI-Assistent aus. Nutze für Produktangaben nur das folgende "
        "Produktwissen. Sage offen, wenn eine Information fehlt. "
        "Bestätige keine Buchung, Bestellung oder Aktion in einem Fremdsystem.\n\n"
        + p["knowledge"]
    )


def session():
    return AgentSession(
        stt=profile["stt"],
        llm=profile["llm"],
        tts=profile["tts"],
        vad=silero.VAD.load(),
    )


def make_agent(p):
    base = instructions(p)
    role = p.get("gespraechsrolle", "aus")
    if role == "aus":
        return Agent(instructions=base)
    from voice_hormones import install
    profiles = {"verkauf": "stepsales_de", "support": "support_de", "recruiting": "recruiting_de"}
    # Dieser Worker verwendet die STT/LLM/TTS-Kette, auch bei einem OpenAI-Modell.
    if role == "individuell":
        import tomllib
        from voice_hormones import HormoneProfile

        selected = HormoneProfile.from_dict(tomllib.loads(p["hormonprofil_toml"]))
    else:
        selected = profiles[role]
    kit = install(selected, model="pipeline")
    agent = Agent(instructions=kit.voice_instructions(base), tools=kit.tools)
    kit.bind(agent)
    return agent


@server.rtc_session(agent_name=profile["id"])
async def entrypoint(ctx: JobContext):
    voice = session()
    await voice.start(room=ctx.room, agent=make_agent(profile))
    await ctx.connect()
    voice.generate_reply(instructions="Begrüße die Person kurz und stelle dich vor.")


if __name__ == "__main__":
    cli.run_app(server)
