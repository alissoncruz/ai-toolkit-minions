#!/usr/bin/env python3
"""Block obvious secrets before a write, commit, or push.

The hook prints a redacted decision. It does not rewrite the tool input and
it does not print the matched value. CLI modes print findings without the value.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shlex
import subprocess
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

MAX_BYTES = 1_048_576
ENTROPY_MIN = 3.5
CORE_RULES = Path(__file__).resolve().parent / "secret-rules.toml"
SHA = re.compile(r"^[0-9a-f]{40}$")
PLACEHOLDER = re.compile(
    r"^(?:changeme|example|dummy|fake|redacted|password|secret|token|xxx+|replace-me|<token>|your-.+)$",
    re.IGNORECASE,
)
VALUE_FLAGS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


@dataclass(frozen=True)
class Rule:
    id: str
    description: str
    service: str
    pattern: re.Pattern[str]
    entropy: bool
    value_group: int
    min_length: int


@dataclass(frozen=True)
class Finding:
    rule_id: str
    path: str
    line: int
    commit: str
    fingerprint: str
    service: str

    def public(self) -> dict:
        return {
            "rule": self.rule_id,
            "path": self.path,
            "line": self.line,
            "commit": self.commit,
            "fingerprint": self.fingerprint,
            "service": self.service,
        }


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def shannon(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    total = len(value)
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def is_placeholder(value: str) -> bool:
    stripped = value.strip()
    if len(stripped) <= 1 or len(set(stripped)) == 1:
        return True
    return bool(PLACEHOLDER.match(stripped))


def fingerprint(rule_id: str, path: str, line: str) -> str:
    payload = f"{rule_id}\n{path}\n{line}".encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def parse_rules(path: Path, seen: set[str]) -> list[Rule]:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        fail(f"regras inválidas em {path.name}: {exc}")
    raw_rules = data.get("rules")
    if not isinstance(raw_rules, list):
        fail(f"regras inválidas em {path.name}")
    parsed: list[Rule] = []
    for item in raw_rules:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            fail(f"regra sem id em {path.name}")
        rule_id = item["id"]
        if rule_id in seen:
            fail(f"regra repetida: {rule_id}")
        seen.add(rule_id)
        regex = item.get("regex")
        if not isinstance(regex, str) or not regex:
            fail(f"regex ausente: {rule_id}")
        try:
            pattern = re.compile(regex)
        except re.error as exc:
            fail(f"regex inválida: {rule_id} ({exc})")
        parsed.append(
            Rule(
                id=rule_id,
                description=str(item.get("description") or rule_id),
                service=str(item.get("service") or ""),
                pattern=pattern,
                entropy=bool(item.get("entropy")),
                value_group=int(item.get("value_group") or 0),
                min_length=int(item.get("min_length") or 8),
            )
        )
    return parsed


def git_root(cwd: Path) -> Path | None:
    proc = git(cwd, ["rev-parse", "--show-toplevel"])
    if proc.returncode != 0:
        return None
    text = proc.stdout.strip()
    return Path(text) if text else None


def project_root(cwd: Path) -> Path:
    return git_root(cwd) or cwd


def load_rules(cwd: Path) -> list[Rule]:
    root = project_root(cwd)
    seen: set[str] = set()
    rules = parse_rules(CORE_RULES, seen)
    manifest = root / ".cursor" / "minions.json"
    if not manifest.is_file():
        return rules
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"minions.json inválido: {exc}")
    packs = data.get("packs") if isinstance(data, dict) else None
    if not isinstance(packs, list) or not all(isinstance(item, str) for item in packs):
        fail("minions.json sem lista packs")
    for name in packs:
        path = root / ".cursor" / "packs" / name / "secret-rules.toml"
        if path.is_file():
            rules.extend(parse_rules(path, seen))
    return rules


def load_allow(cwd: Path) -> set[str]:
    path = project_root(cwd) / ".secret-scan-allow"
    if not path.is_file():
        return set()
    allowed: set[str] = set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        token = raw.split("#", 1)[0].strip()
        if token:
            allowed.add(token)
    return allowed


def scan_text(text: str, path: str, rules: list[Rule], allowed: set[str], commit: str = "") -> list[Finding]:
    if "\0" in text or len(text.encode("utf-8", "replace")) > MAX_BYTES:
        return []
    findings: list[Finding] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if "gitleaks:allow" in line:
            continue
        for rule in rules:
            match = rule.pattern.search(line)
            if match is None:
                continue
            if rule.entropy:
                if rule.value_group < 1:
                    continue
                try:
                    value = match.group(rule.value_group)
                except IndexError:
                    continue
                if len(value) < rule.min_length or is_placeholder(value) or shannon(value) < ENTROPY_MIN:
                    continue
            stamp = fingerprint(rule.id, path, line)
            if stamp in allowed:
                continue
            findings.append(
                Finding(
                    rule_id=rule.id,
                    path=path,
                    line=number,
                    commit=commit,
                    fingerprint=stamp,
                    service=rule.service,
                )
            )
            break
    return findings


def git(cwd: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def too_big(cwd: Path, spec: str) -> bool:
    proc = git(cwd, ["cat-file", "-s", spec])
    if proc.returncode != 0:
        return False
    try:
        return int(proc.stdout.strip()) > MAX_BYTES
    except ValueError:
        return False


def parse_patch(diff: str, commit: str = "") -> list[tuple[str, int, str, str]]:
    path = ""
    current = commit
    new_line = 0
    rows: list[tuple[str, int, str, str]] = []
    for line in diff.splitlines():
        if SHA.match(line):
            current = line
            path = ""
            continue
        if line.startswith("diff --git "):
            path = ""
            continue
        if line.startswith("+++ "):
            name = line[4:]
            if name == "/dev/null":
                path = ""
            elif name.startswith("b/"):
                path = name[2:]
            else:
                path = name
            continue
        if line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            new_line = int(match.group(1)) if match else 0
            continue
        if line.startswith("+"):
            rows.append((path, new_line, line[1:], current))
            new_line += 1
            continue
        if line.startswith("-") or line.startswith("\\"):
            continue
        if path:
            new_line += 1
    return rows


def scan_patch(diff: str, cwd: Path, rules: list[Rule], allowed: set[str], staged: bool) -> list[Finding]:
    skipped: set[tuple[str, str]] = set()
    seen: set[tuple[str, str]] = set()
    findings: list[Finding] = []
    for path, number, text, commit in parse_patch(diff):
        key = (path, commit)
        if key in skipped:
            continue
        if key not in seen:
            seen.add(key)
            spec = f":{path}" if staged else f"{commit}:{path}"
            if path and too_big(cwd, spec):
                skipped.add(key)
                continue
        for found in scan_text(text, path, rules, allowed, commit):
            findings.append(
                Finding(
                    rule_id=found.rule_id,
                    path=path,
                    line=number,
                    commit=commit,
                    fingerprint=found.fingerprint,
                    service=found.service,
                )
            )
    return findings


def staged_diff(cwd: Path) -> str:
    proc = git(cwd, ["diff", "--cached", "--unified=0", "--no-color"])
    if proc.returncode != 0:
        raise RuntimeError("diff")
    return proc.stdout


def log_patch(cwd: Path, args: list[str]) -> str:
    proc = git(cwd, ["log", "-p", "--unified=0", "--pretty=format:%H", *args])
    if proc.returncode != 0:
        raise RuntimeError("log")
    return proc.stdout


def unpushed_args(cwd: Path) -> list[str] | None:
    if git(cwd, ["rev-parse", "--verify", "HEAD"]).returncode != 0:
        return None
    upstream = git(cwd, ["rev-parse", "--abbrev-ref", "@{upstream}"])
    if upstream.returncode == 0 and upstream.stdout.strip():
        return [f"{upstream.stdout.strip()}..HEAD"]
    pending = git(cwd, ["rev-list", "HEAD", "--not", "--remotes"])
    if pending.returncode != 0 or not pending.stdout.strip():
        return None
    return ["HEAD", "--not", "--remotes"]


def split_segments(command: str) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    quote = ""
    index = 0
    while index < len(command):
        char = command[index]
        if quote:
            buf.append(char)
            if char == quote:
                quote = ""
            index += 1
            continue
        if char in "\"'":
            quote = char
            buf.append(char)
            index += 1
            continue
        if command.startswith("&&", index) or command.startswith("||", index):
            parts.append("".join(buf))
            buf = []
            index += 2
            continue
        if char in ";\n":
            parts.append("".join(buf))
            buf = []
            index += 1
            continue
        buf.append(char)
        index += 1
    if buf:
        parts.append("".join(buf))
    return [part.strip() for part in parts if part.strip()]


def git_operation(segment: str) -> tuple[str | None, Path | None]:
    try:
        tokens = shlex.split(segment)
    except ValueError:
        return None, None
    while tokens and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[0]):
        tokens.pop(0)
    if not tokens or Path(tokens[0]).name != "git":
        return None, None
    override: Path | None = None
    index = 1
    while index < len(tokens):
        token = tokens[index]
        if token in VALUE_FLAGS:
            if token == "-C" and index + 1 < len(tokens):
                override = Path(tokens[index + 1])
            index += 2
            continue
        if token.startswith("-"):
            index += 1
            continue
        return token, override
    return None, None


def walk_strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        found: list[str] = []
        for item in value.values():
            found.extend(walk_strings(item))
        return found
    if isinstance(value, list):
        found = []
        for item in value:
            found.extend(walk_strings(item))
        return found
    return []


def tool_path(tool_input: object) -> str:
    if not isinstance(tool_input, dict):
        return ""
    for key in ("path", "file_path", "target_notebook"):
        value = tool_input.get(key)
        if isinstance(value, str):
            return value
    return ""


def allow() -> dict:
    return {"permission": "allow"}


def deny(finding: Finding, where: str, extra: int) -> dict:
    service = f" Serviço: {finding.service}." if finding.service else ""
    more = f" Mais {extra} achado(s)." if extra else ""
    message = (
        f"Segredo detectado ({finding.rule_id}) em {where}.{service} "
        "O valor foi omitido. Não grave nem envie. Use a skill secret-scan. "
        "Apagar o arquivo não invalida a credencial: revogue e gire a chave. "
        "Ela continua no histórico do git."
        f"{more}"
    )
    return {"permission": "deny", "user_message": message, "agent_message": message}


def unread_diff() -> dict:
    message = "Não consegui ler o diff para procurar segredo. O commit ou o push fica bloqueado."
    return {"permission": "deny", "user_message": message, "agent_message": message}


def scan_operation(kind: str, cwd: Path) -> list[Finding]:
    rules = load_rules(cwd)
    allowed = load_allow(cwd)
    if kind == "commit":
        return scan_patch(staged_diff(cwd), cwd, rules, allowed, staged=True)
    args = unpushed_args(cwd)
    if not args:
        return []
    return scan_patch(log_patch(cwd, args), cwd, rules, allowed, staged=False)


def emit(payload: dict) -> None:
    json.dump(payload, sys.stdout)
    sys.stdout.write("\n")


def read_payload() -> dict:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def pre_tool(payload: dict) -> dict:
    cwd = Path(str(payload.get("cwd") or os.getcwd()))
    tool_input = payload.get("tool_input")
    chunks = walk_strings(tool_input)
    if not chunks:
        return allow()
    path = tool_path(tool_input)
    rules = load_rules(cwd)
    allowed = load_allow(cwd)
    findings: list[Finding] = []
    for chunk in chunks:
        findings.extend(scan_text(chunk, path, rules, allowed))
    if not findings:
        return allow()
    where = f"{path}:{findings[0].line}" if path else "entrada"
    return deny(findings[0], where, len(findings) - 1)


def before_shell(payload: dict) -> dict:
    cwd = Path(str(payload.get("cwd") or os.getcwd()))
    command = str(payload.get("command") or "")
    rules = load_rules(cwd)
    allowed = load_allow(cwd)
    command_hits = scan_text(command, "", rules, allowed)
    if command_hits:
        return deny(command_hits[0], "comando", len(command_hits) - 1)
    for segment in split_segments(command):
        action, override = git_operation(segment)
        if action not in {"commit", "push"}:
            continue
        scan_cwd = cwd
        if override is not None:
            scan_cwd = override if override.is_absolute() else cwd / override
        try:
            findings = scan_operation(action, scan_cwd)
        except RuntimeError:
            return unread_diff()
        if findings:
            first = findings[0]
            where = f"{first.path}:{first.line}" if first.path else "diff"
            return deny(first, where, len(findings) - 1)
    return allow()


def emit_cli(findings: list[Finding]) -> None:
    json.dump({"findings": [item.public() for item in findings]}, sys.stdout)
    sys.stdout.write("\n")
    raise SystemExit(1 if findings else 0)


def cli(mode: str, range_spec: str) -> None:
    cwd = Path.cwd()
    rules = load_rules(cwd)
    allowed = load_allow(cwd)
    if mode == "--staged":
        try:
            diff = staged_diff(cwd)
        except RuntimeError:
            fail("não consegui ler o diff")
        emit_cli(scan_patch(diff, cwd, rules, allowed, staged=True))
    if mode == "--all":
        try:
            diff = log_patch(cwd, ["--all"])
        except RuntimeError:
            fail("não consegui ler o histórico")
        emit_cli(scan_patch(diff, cwd, rules, allowed, staged=False))
    if range_spec.startswith("-"):
        fail("intervalo inválido")
    try:
        diff = log_patch(cwd, [range_spec])
    except RuntimeError:
        fail("não consegui ler o intervalo")
    emit_cli(scan_patch(diff, cwd, rules, allowed, staged=False))


def main() -> None:
    argv = sys.argv[1:]
    if not argv:
        fail("uso: secret-scan.py pre-tool|before-shell|--staged|--range <intervalo>|--all")
    mode = argv[0]
    if mode == "pre-tool":
        emit(pre_tool(read_payload()))
        return
    if mode == "before-shell":
        emit(before_shell(read_payload()))
        return
    if mode == "--staged" and len(argv) == 1:
        cli(mode, "")
    if mode == "--all" and len(argv) == 1:
        cli(mode, "")
    if mode == "--range" and len(argv) == 2:
        cli(mode, argv[1])
    fail("uso: secret-scan.py pre-tool|before-shell|--staged|--range <intervalo>|--all")


if __name__ == "__main__":
    main()
