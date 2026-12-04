#!/usr/bin/env python3
"""Feed the secret scanner fixtures built at runtime and check the decision."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCANNER = ROOT / ".cursor" / "hooks" / "secret-scan.py"


def pat() -> str:
    return "gh" + "p_" + ("a" * 36)


def fine_grained() -> str:
    return "github_" + "pat_" + ("a" * 22)


def stripe() -> str:
    return "sk_" + "live_" + ("b" * 16)


def slack() -> str:
    return "xo" + "xb-" + ("1" * 12) + "-" + ("2" * 12) + "-" + ("d" * 24)


def aws_id() -> str:
    return "AK" + "IA" + ("Z" * 16)


def aws_secret_line() -> str:
    return "aws_secret_access_key = \"" + ("c" * 40) + "\""


def private_key() -> str:
    return "-----BE" + "GIN " + "RSA " + "PRIVATE " + "KEY-----"


def jwt() -> str:
    return "ey" + "J" + ("a" * 12) + "." + ("b" * 12) + "." + ("c" * 12)


def noisy() -> str:
    return "".join(["aB3", "xQ9", "mZ2", "pL7", "vN4", "kR8"])


def connection() -> str:
    return "postgres://app:" + noisy() + "@db.internal/app"


def assignment() -> str:
    return "api_key = \"" + noisy() + "\""


def expect(name: str, actual, wanted) -> None:
    if actual != wanted:
        raise SystemExit(f"{name}: got {actual!r}, want {wanted!r}")


def assert_hidden(secret: str, completed: subprocess.CompletedProcess[str]) -> None:
    if secret and secret in completed.stdout + completed.stderr:
        raise SystemExit("saída contém o valor do teste")


def run(mode: str, payload: dict | None = None, cwd: Path | None = None, args: list[str] | None = None):
    command = [sys.executable, str(SCANNER), *(args if args is not None else [mode])]
    completed = subprocess.run(
        command,
        input=json.dumps(payload) if payload is not None else None,
        text=True,
        capture_output=True,
        cwd=cwd,
        check=False,
    )
    return completed


def decision(mode: str, payload: dict, secret: str = "", cwd: Path | None = None) -> dict:
    completed = run(mode, payload, cwd)
    assert_hidden(secret, completed)
    expect(f"{mode} exit", completed.returncode, 0)
    return json.loads(completed.stdout)


def write_hook(contents: str, secret: str, path: str = "src/config.py", cwd: Path | None = None) -> dict:
    payload = {"cwd": str(cwd or ROOT), "tool_input": {"path": path, "contents": contents}}
    return decision("pre-tool", payload, secret, cwd)


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


def init_repo(repo: Path) -> None:
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "dev@example.com")
    git(repo, "config", "user.name", "Dev")


def cli(repo: Path, args: list[str], secrets: list[str]) -> tuple[int, dict]:
    completed = run("", cwd=repo, args=args)
    for secret in secrets:
        assert_hidden(secret, completed)
    payload = json.loads(completed.stdout) if completed.stdout.strip() else {}
    return completed.returncode, payload


def main() -> None:
    samples = {
        "private-key": private_key() + "\n",
        "github-pat": pat() + "\n",
        "github-fine-grained-pat": fine_grained() + "\n",
        "stripe-live": stripe() + "\n",
        "slack-token": slack() + "\n",
        "aws-access-key": aws_id() + "\n",
        "aws-secret-key": aws_secret_line() + "\n",
        "jwt": jwt() + "\n",
        "connection-string": connection() + "\n",
        "generic-assignment": assignment() + "\n",
    }
    for rule_id, contents in samples.items():
        secret = contents.strip()
        result = write_hook(contents, secret)
        expect(rule_id, result["permission"], "deny")
        expect(f"{rule_id} names rule", rule_id in result["agent_message"], True)
        expect(f"{rule_id} asks skill", "secret-scan" in result["agent_message"], True)

    for contents in (
        "api_key = \"changeme\"\n",
        "api_key = \"your-api-key\"\n",
        "api_key = \"xxxxxxxx\"\n",
        "password = \"password\"\n",
        "api_key = \"aB3xQ9m\"\n",
        assignment() + "  # gitleaks:allow\n",
        pat() + "  # gitleaks:allow\n",
        "print('hello')\n",
    ):
        secret = pat() if pat() in contents else noisy() if noisy() in contents else ""
        result = write_hook(contents, secret)
        expect(f"allow {contents[:24]}", result["permission"], "allow")

    rules_text = (ROOT / ".cursor" / "hooks" / "secret-rules.toml").read_text(encoding="utf-8")
    script_text = SCANNER.read_text(encoding="utf-8")
    for label, contents in (("rules", rules_text), ("script", script_text)):
        result = write_hook(contents, "")
        expect(f"self {label}", result["permission"], "allow")

    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        readme = repo / "README.md"
        readme.write_text("hello\n", encoding="utf-8")
        git(repo, "add", "README.md")
        git(repo, "commit", "-q", "-m", "init")
        source = repo / "src"
        source.mkdir()
        first = pat()
        second = stripe()
        leaked = source / "config.py"
        leaked.write_text(f"token = \"{first}\"\nkey = \"{second}\"\n", encoding="utf-8")
        git(repo, "add", "src/config.py")
        code, payload = cli(repo, ["--staged"], [first, second])
        expect("staged exit", code, 1)
        rules = {item["rule"] for item in payload["findings"]}
        expect("staged rules", rules, {"github-pat", "stripe-live"})
        kept = next(item for item in payload["findings"] if item["rule"] == "stripe-live")
        (repo / ".secret-scan-allow").write_text(
            f"# exemplo de documentação\n{kept['fingerprint']}\n",
            encoding="utf-8",
        )
        code, payload = cli(repo, ["--staged"], [first, second])
        expect("allowlist exit", code, 1)
        left = [item["rule"] for item in payload["findings"]]
        expect("allowlist keeps the other", left, ["github-pat"])

        blocked = write_hook(leaked.read_text(encoding="utf-8"), first, "src/config.py", repo)
        expect("write still blocks", blocked["permission"], "deny")
        expect("write names the other rule", "github-pat" in blocked["agent_message"], True)
        rerun = run(
            "pre-tool",
            {"cwd": str(repo), "tool_input": {"path": "src/config.py", "contents": leaked.read_text(encoding="utf-8")}},
            repo,
        )
        assert_hidden(second, rerun)

        git(repo, "reset", "-q", "HEAD")
        readme.write_text("hello\nworld\n", encoding="utf-8")
        git(repo, "add", "README.md")
        clean = decision("before-shell", {"command": "git commit -m ok", "cwd": str(repo)}, cwd=repo)
        expect("clean commit", clean["permission"], "allow")
        code, payload = cli(repo, ["--staged"], [])
        expect("clean staged", code, 0)
        expect("clean findings", payload["findings"], [])

        leaked.write_text(assignment() + "\n", encoding="utf-8")
        git(repo, "add", "src/config.py")
        dirty = decision(
            "before-shell",
            {"command": "git commit -m ok", "cwd": str(repo)},
            noisy(),
            repo,
        )
        expect("dirty commit", dirty["permission"], "deny")
        expect("dirty path", "src/config.py" in dirty["agent_message"], True)

        git(repo, "reset", "-q", "HEAD")
        git(repo, "add", "README.md")
        git(repo, "commit", "-q", "-m", "docs")
        pushed = decision("before-shell", {"command": "git push origin HEAD", "cwd": str(repo)}, cwd=repo)
        expect("clean push", pushed["permission"], "allow")

        secret_file = repo / "src" / "leaked.py"
        secret_file.write_text(private_key() + "\n", encoding="utf-8")
        git(repo, "add", "src/leaked.py")
        git(repo, "commit", "-q", "-m", "add key")
        blocked_push = decision(
            "before-shell",
            {"command": "git push", "cwd": str(repo)},
            private_key(),
            repo,
        )
        expect("dirty push", blocked_push["permission"], "deny")

        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        parent = subprocess.run(
            ["git", "rev-parse", "HEAD^"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        code, payload = cli(repo, ["--range", f"{parent}..{head}"], [private_key()])
        expect("range exit", code, 1)
        expect("range rule", payload["findings"][0]["rule"], "private-key")
        expect("range commit", payload["findings"][0]["commit"], head)

        plain = decision("before-shell", {"command": "ls", "cwd": str(repo)}, cwd=repo)
        expect("plain command", plain["permission"], "allow")
        exported = decision(
            "before-shell",
            {"command": "export TOKEN=" + pat(), "cwd": str(repo)},
            pat(),
            repo,
        )
        expect("command text", exported["permission"], "deny")
        expect("command hides value", "comando" in exported["agent_message"], True)

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        pack = project / ".cursor" / "packs" / "fixture"
        pack.mkdir(parents=True)
        (project / ".cursor" / "minions.json").write_text(
            json.dumps({"requested": ["fixture"], "packs": ["fixture"], "files": []}),
            encoding="utf-8",
        )
        (pack / "secret-rules.toml").write_text(
            "[[rules]]\nid = \"pack-marker\"\ndescription = \"marcador\"\nservice = \"\"\n"
            "regex = \"PACKMARKER_[A-Z]{8}\"\n",
            encoding="utf-8",
        )
        marker = "PACK" + "MARKER_" + "ABCDEFGH"
        result = write_hook(marker + "\n", marker, "src/app.py", project)
        expect("pack rule", result["permission"], "deny")
        expect("pack id", "pack-marker" in result["agent_message"], True)

        (pack / "secret-rules.toml").write_text(
            "[[rules]]\nid = \"github-pat\"\ndescription = \"duplicada\"\nservice = \"\"\n"
            "regex = \"PACKMARKER_[A-Z]{8}\"\n",
            encoding="utf-8",
        )
        completed = run(
            "pre-tool",
            {"cwd": str(project), "tool_input": {"path": "a.py", "contents": "x"}},
            project,
        )
        expect("duplicate exit", completed.returncode, 1)
        expect("duplicate text", "regra repetida: github-pat" in completed.stderr, True)

    print("secret-scan: ok")


if __name__ == "__main__":
    main()
