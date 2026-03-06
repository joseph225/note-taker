import readline  # noqa: F401 — enables arrow-key history in input()
import subprocess
import sys

import click

from .agent import Agent
from .config import Config, load_config
from .llm import get_llm_client
from .server import start_local_server
from .transcribe import transcribe_audio
BANNER = """
╔══════════════════════════════════════╗
║   Meeting Intelligence Agent         ║         ║
╚══════════════════════════════════════╝
"""
def _model_name(config: Config) -> str:
    if config.backend == "anthropic":
        return config.anthropic_model
    elif config.backend == "gemini":
        return config.gemini_model
    return f"{config.local_model} @ {config.local_base_url}"

@click.command()
@click.option("--backend", default=None, help="LLM backend: anthropic or local")
@click.option("--model", default=None, help="Model name or HuggingFace/GGUF path")
@click.option("--audio", default=None, help="Path to the audio file to transcribe")
@click.option("-p", "--prompt", default=None, help="Run a single prompt non-interactively and exit")
def main(backend: str | None, model: str | None, audio: str | None, prompt: str | None) -> None:
    config = load_config()
# CLI flags override env vars
    if backend:
        config.backend = backend  # type: ignore[assignment]
    if model:
        if config.backend == "anthropic":
            config.anthropic_model = model
        elif config.backend == "gemini":
            config.gemini_model = model
        else:
            config.local_model = model

    server_proc: subprocess.Popen | None = None
    if config.backend == "local" and model:
        server_proc = start_local_server(config)

    try:
        if audio:
            transcript = transcribe_audio(audio)
        else:
            print("No audio file provided")
            sys.exit(1)

        llm = get_llm_client(config)
        agent = Agent(llm=llm, config=config)

        # Non-interactive mode: run one prompt and exit
       
        try:
            agent.run_turn(f"Process {transcript} and save the summary as call_summary.md")
        except Exception as e:
            print(f"[error] {e}")
            sys.exit(1)
            return

        print(BANNER)
        print(f"  Backend : {config.backend}")
        print(f"  Model   : {_model_name(config)}")
       

    finally:
        if server_proc is not None:
            server_proc.terminate()
            server_proc.wait()
