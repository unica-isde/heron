"""Command-line interface: ``python -m heron <path>``.

``--assess`` adds an LLM second opinion per email (Module 8). It degrades gracefully:
without ``GEMINI_API_KEY`` (when the provider is Gemini) or the ``[ai]`` extra it warns and
shows the heuristic verdicts only, and a failed model call never hides the heuristic result.

``heron ask "<question>"`` answers from the playbooks in ``docs/playbooks/``, and
``heron investigate <file.eml>`` lets the agent investigate one message (Module 8).
"""

import argparse
import json
import logging
import sys
import uuid
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import ValidationError

from heron.ai.llm import LLMClient
from heron.config import Settings
from heron.logs import configure_logging, request_id
from heron.models import ParsedEmail, TriageResult, Verdict
from heron.parser import parse_eml
from heron.scorer import triage
from heron.storage import VerdictStore

if TYPE_CHECKING:  # only for the type checker: the [ai] extra may not be installed
    from heron.ai.rag import Chunk, Retriever

logger = logging.getLogger("heron")


def build_parser() -> argparse.ArgumentParser:
    """Return the parser of the command-line arguments."""
    parser = argparse.ArgumentParser(prog="heron", description="Triage phishing emails.")
    parser.add_argument("path", type=Path, help="an .eml file or a folder of .eml files")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--db", help="also store the verdicts in this SQLite file ($HERON_DB)")
    parser.add_argument("--assess", action="store_true", help="add an LLM second opinion")
    parser.add_argument("-v", "--verbose", action="store_true", help="log every verdict")
    return parser


def read_mail(path: Path) -> list[ParsedEmail]:
    """Parse one .eml file, or every .eml file in a folder, in name order."""
    files = sorted(path.glob("*.eml")) if path.is_dir() else [path]
    emails = []
    for file in files:
        with open(file, encoding="utf-8", errors="ignore") as f:
            emails.append(parse_eml(f.read(), file.name))
    return emails


def check_mail(path: Path) -> list[TriageResult]:
    """Triage one .eml file, or every .eml file in a folder, in name order."""
    return [triage(email) for email in read_mail(path)]


def llm_client(settings: Settings) -> LLMClient:
    """The configured model: Gemini (the default) or a local model through Ollama."""
    if settings.llm_provider == "ollama":
        from heron.ai.ollama import OllamaClient  # the [ai] extra

        return OllamaClient.from_settings(settings)
    from heron.ai.gemini import GeminiClient  # the [ai] extra

    return GeminiClient.from_settings(settings)


def missing_key(settings: Settings) -> bool:
    """Gemini needs a key; a local Ollama server does not."""
    return settings.llm_provider == "gemini" and settings.gemini_api_key is None


def assess(emails: list[ParsedEmail], settings: Settings) -> dict[str, dict[str, object]]:
    """LLM assessments by email id; empty, with a warning, when the AI layer is unavailable."""
    if missing_key(settings):
        print("warning: --assess needs GEMINI_API_KEY; heuristic verdicts only", file=sys.stderr)
        return {}
    try:
        from heron.ai.classify import AssessmentError, generate_assessment
        from heron.ai.llm import LLMResponseError, LLMTransportError

        client = llm_client(settings)
    except ImportError:  # the [ai] extra (google-genai, ollama, ...) is not installed
        print("warning: --assess needs the [ai] extra; heuristic verdicts only", file=sys.stderr)
        return {}
    out: dict[str, dict[str, object]] = {}
    for email in emails:
        try:
            out[email.email_id] = generate_assessment(email, client).model_dump()
        except (AssessmentError, LLMResponseError, LLMTransportError) as exc:
            print(f"warning: no AI assessment for {email.email_id}: {exc}", file=sys.stderr)
    return out


def report(results: list[TriageResult], assessments: dict[str, dict[str, object]]) -> None:
    """Print each verdict with the findings behind it, then a summary."""
    for r in results:
        print(f"{r.email_id:<28} {r.verdict:<10} score={r.score}")
        for f in r.findings:
            print(f"    - {f.code} (+{f.weight}): {f.detail}")
        if (ai := assessments.get(r.email_id)) is not None:
            print(f"    AI second opinion: {ai['verdict']} (confidence {ai['confidence']})")
    counts = Counter(r.verdict for r in results)
    print(
        f"{len(results)} emails: {counts[Verdict.PHISHING]} phishing, "
        f"{counts[Verdict.SUSPICIOUS]} suspicious, {counts[Verdict.BENIGN]} benign"
    )


def playbook_retriever(chunks: "list[Chunk]", settings: Settings) -> "Retriever":
    """BM25 (the default, offline) or embeddings from a local Ollama model."""
    from heron.ai.rag import EmbeddingRetriever, KeywordRetriever  # the [ai] extra

    if settings.retriever == "embeddings":
        from heron.ai.ollama import OllamaClient

        embedder = OllamaClient.from_settings(settings)
        return EmbeddingRetriever(chunks, embedder, min_similarity=settings.min_similarity)
    return KeywordRetriever(chunks)


def ask(argv: list[str], settings: Settings) -> int:
    """``heron ask "<question>"``: a RAG answer from the playbooks, with its sources."""
    parser = argparse.ArgumentParser(prog="heron ask", description="Ask the SOC playbooks.")
    parser.add_argument("question")
    parser.add_argument("--docs", type=Path, default=Path("docs/playbooks"))
    args = parser.parse_args(argv)
    from heron.ai.rag import answer, load_markdown_chunks

    if missing_key(settings):
        print("error: heron ask needs GEMINI_API_KEY", file=sys.stderr)
        return 2
    retriever = playbook_retriever(load_markdown_chunks(args.docs), settings)
    result = answer(args.question, retriever, llm_client(settings))
    print(result.text)
    print("sources:", ", ".join(result.sources) or "(none)")
    return 0


def investigate(argv: list[str], settings: Settings) -> int:
    """``heron investigate <file.eml>``: the agent investigates one message with its tools."""
    parser = argparse.ArgumentParser(prog="heron investigate", description="Ask the agent.")
    parser.add_argument("eml", type=Path)
    parser.add_argument("--question", default="Is this email phishing? Name the evidence.")
    parser.add_argument("--max-turns", type=int, default=6)
    args = parser.parse_args(argv)
    from heron.ai.agent import AgentError, make_default_tools, run_agent  # the [ai] extra
    from heron.ai.gemini import GeminiClient

    if settings.llm_provider != "gemini":  # the agent needs tool calls: only GeminiClient.chat()
        print("error: heron investigate runs on Gemini only (HERON_LLM_PROVIDER)", file=sys.stderr)
        return 2
    if settings.gemini_api_key is None:
        print("error: heron investigate needs GEMINI_API_KEY", file=sys.stderr)
        return 2
    if not args.eml.is_file():
        print("error: no such file:", args.eml, file=sys.stderr)
        return 2
    [email] = read_mail(args.eml)
    client = GeminiClient.from_settings(settings)
    try:
        print(run_agent(args.question, make_default_tools(email), client, args.max_turns))
    except AgentError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the triage on the path given on the command line; return the exit code."""
    try:
        settings = Settings()
    except ValidationError as exc:
        print(f"error: invalid configuration:\n{exc}", file=sys.stderr)
        return 2
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["ask"]:
        return ask(argv[1:], settings)
    if argv[:1] == ["investigate"]:
        return investigate(argv[1:], settings)
    args = build_parser().parse_args(argv)
    configure_logging("DEBUG" if args.verbose else settings.log_level)
    request_id.set(uuid.uuid4().hex[:12])
    try:
        emails = read_mail(args.path)
    except FileNotFoundError:
        print("error: no such file or folder:", args.path, file=sys.stderr)
        return 2
    results = [triage(email) for email in emails]
    assessments = assess(emails, settings) if args.assess else {}
    for r in results:
        logger.debug(
            "verdict", extra={"email_id": r.email_id, "verdict": r.verdict, "score": r.score}
        )
    flagged = sum(1 for r in results if r.verdict != Verdict.BENIGN)
    logger.info("triaged %d emails, %d flagged", len(results), flagged, extra={"flagged": flagged})
    db = args.db or settings.db
    if db:
        store = VerdictStore(db)
        saved = store.save(results)
        store.close()
        logger.info("stored %d verdicts", saved, extra={"db": db})
    if args.json:
        rows = [asdict(r) for r in results]
        if args.assess:
            for row in rows:
                row["assessment"] = assessments.get(row["email_id"])
        print(json.dumps(rows, indent=2))
    else:
        report(results, assessments)
    return 0
