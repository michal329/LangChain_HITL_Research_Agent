"""Builds docs/flow-video/index.html from template.html.

Every code line shown in the video is read here, from the repository at build
time (plus one langchain library file and one pre-fix version from git), so
the code panel never drifts from the real code. narration.md holds the
spoken transcript, one paragraph per on-screen caption.

    python docs/flow-video/build.py
"""
import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent

SHOWN = [
    "main.py", "app.py", "Dockerfile", ".env.example", ".github/workflows/ci.yml",
    "config/settings.py", "agents/info_agent.py", "middleware/hitl.py",
    "tools/search_tool.py", "tools/approve_tool.py",
    "services/state_service.py", "services/chat_service.py",
    "services/approval_service.py", "services/source_service.py",
    "ui/chat.py", "ui/hitl_panel.py", "ui/sidebar.py", "ui/header.py",
    "tests/test_approval_service.py", "tests/test_search_tool.py",
]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def main():
    files = {}
    for rel in SHOWN:
        files[rel] = {"s": 1, "l": (ROOT / rel).read_text(encoding="utf-8").splitlines()}

    # The resume-order bug, as it was before commit 7e42cec.
    files["ui/hitl_panel.py@7e42cec^"] = {"s": 1, "l": git("show", "7e42cec^:ui/hitl_panel.py").splitlines()}

    # The library code that actually pauses the graph (the after_model hook).
    try:
        import langchain
        import langchain.agents.middleware.human_in_the_loop as hitl
        lines = pathlib.Path(hitl.__file__).read_text(encoding="utf-8").splitlines()
        start = next(i for i, l in enumerate(lines) if l.strip().startswith("def after_model("))
        end = next(i for i in range(start, len(lines)) if lines[i].strip().startswith("async def aafter_model("))
        files["lib:human_in_the_loop.py"] = {
            "s": start + 1,
            "l": lines[start:end],
            "label": f"site-packages/langchain/agents/middleware/human_in_the_loop.py · langchain {langchain.__version__}",
        }
    except Exception as exc:  # library not installed: the beats that use it show a note instead
        print("langchain not importable, library excerpt skipped:", exc)

    # Narration (the transcript): "## caption" followed by the spoken paragraph.
    nar, cap = {}, None
    for line in (HERE / "narration.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cap = line[3:].strip()
        elif cap and line.strip():
            nar[cap] = (nar.get(cap, "") + " " + line.strip()).strip()

    tree = git("ls-files").splitlines()
    sha = git("rev-parse", "--short", "HEAD").strip()

    html = (HERE / "template.html").read_text(encoding="utf-8")
    payload = json.dumps({"files": files, "tree": tree, "sha": sha, "nar": nar}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")
    html = html.replace("/*__DATA__*/null", payload)
    (HERE / "index.html").write_text(html, encoding="utf-8")
    print(f"wrote index.html ({len(html) // 1024} KB) from {sha}")


if __name__ == "__main__":
    main()
