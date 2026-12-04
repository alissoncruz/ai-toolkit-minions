#!/usr/bin/env python3
"""Sync the toolkit core and selected packs into a project."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURSOR = ROOT / ".cursor"
SKIP_DIRS = {
    ".git",
    ".cursor",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "target",
    "vendor",
    "venv",
}
GRADLE_FILES = {"build.gradle", "build.gradle.kts"}
KOTLIN_SCRIPT_SKIP = {"build.gradle.kts", "settings.gradle.kts"}
SUGGEST_ORDER = ("java", "kotlin", "python", "typescript", "go", "maven")
LEGACY_REL = (
    "rules/architecture.mdc",
    "rules/java-hexagonal.mdc",
    "rules/maven.mdc",
    "skills/add-module/SKILL.md",
    "skills/add-use-case/SKILL.md",
)
COMMAND_KEYS = ("test", "lint", "build")


class SyncError(Exception):
    pass


def fail(message: str) -> None:
    raise SyncError(message)


def pack_dir(name: str) -> Path:
    return ROOT / "packs" / name


def read_pack(name: str) -> dict:
    if name.startswith("_"):
        fail(f"pack desconhecido: {name}")
    path = pack_dir(name) / "pack.json"
    if not path.is_file():
        fail(f"pack desconhecido: {name}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"pack.json inválido em {name}: {exc}")
    if not isinstance(data, dict):
        fail(f"pack.json inválido em {name}")
    if data.get("name") != name:
        fail(f"pack {name} declara name {data.get('name')!r}")
    if data.get("kind") not in {"language", "layer"}:
        fail(f"pack {name} precisa de kind language ou layer")
    requires = data.get("requires")
    if not isinstance(requires, list) or not all(isinstance(item, str) for item in requires):
        fail(f"pack {name} precisa de requires como lista de nomes")
    commands = data.get("commands")
    if not isinstance(commands, dict):
        fail(f"pack {name} precisa de commands")
    for key in COMMAND_KEYS:
        if key not in commands:
            fail(f"pack {name} não declara commands.{key}")
        value = commands[key]
        if value is not None and not isinstance(value, str):
            fail(f"pack {name} commands.{key} deve ser texto ou null")
    return data


def resolve(names: list[str]) -> list[str]:
    resolved: list[str] = []
    seen: set[str] = set()

    def visit(name: str) -> None:
        if name in seen:
            return
        data = read_pack(name)
        seen.add(name)
        for required in data["requires"]:
            if not (pack_dir(required) / "pack.json").is_file() or required.startswith("_"):
                fail(f"pack {name} exige {required}, e esse pack não existe")
            visit(required)
        resolved.append(name)

    for name in names:
        visit(name)
    return resolved


def iter_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted(path for path in folder.rglob("*") if path.is_file())


def core_files() -> dict[str, Path]:
    files: dict[str, Path] = {}
    for sub in ("rules", "skills", "hooks"):
        base = CURSOR / sub
        for path in iter_files(base):
            files[path.relative_to(CURSOR).as_posix()] = path
    hooks_json = CURSOR / "hooks.json"
    if not hooks_json.is_file():
        fail("núcleo sem .cursor/hooks.json")
    files["hooks.json"] = hooks_json
    plan = ROOT / "templates" / "PLAN.md"
    if not plan.is_file():
        fail("núcleo sem templates/PLAN.md")
    files["templates/PLAN.md"] = plan
    secret_scan = ROOT / "templates" / "secret-scan.yml"
    if not secret_scan.is_file():
        fail("núcleo sem templates/secret-scan.yml")
    files["templates/secret-scan.yml"] = secret_scan
    return files


def pack_files(name: str) -> dict[str, Path]:
    base = pack_dir(name)
    files: dict[str, Path] = {f"packs/{name}/pack.json": base / "pack.json"}
    secret_rules = base / "secret-rules.toml"
    if secret_rules.is_file():
        files[f"packs/{name}/secret-rules.toml"] = secret_rules
    for path in iter_files(base / "rules"):
        files[f"rules/{path.relative_to(base / 'rules').as_posix()}"] = path
    for path in iter_files(base / "skills"):
        files[f"skills/{path.relative_to(base / 'skills').as_posix()}"] = path
    for path in iter_files(base / "templates"):
        rel = path.relative_to(base / "templates").as_posix()
        files[f"templates/{name}/{rel}"] = path
    return files


def build_map(pack_names: list[str]) -> dict[str, Path]:
    files = core_files()
    for name in pack_names:
        for rel, source in pack_files(name).items():
            if rel in files:
                fail(f"arquivo repetido: {rel} ({name})")
            files[rel] = source
    return files


def manifest_path(dest: Path) -> Path:
    return dest / ".cursor" / "minions.json"


def read_manifest(dest: Path) -> dict | None:
    path = manifest_path(dest)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"manifesto inválido: {exc}")
    if not isinstance(data, dict):
        fail("manifesto inválido")
    for key in ("requested", "packs", "files"):
        if not isinstance(data.get(key), list):
            fail(f"manifesto sem lista {key}")
    return data


def write_manifest(dest: Path, requested: list[str], packs: list[str], files: list[str]) -> None:
    path = manifest_path(dest)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"requested": requested, "packs": packs, "files": files}
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def listed(names: list[str]) -> str:
    return " ".join(names) if names else "nenhum"


def walk_markers(dest: Path) -> dict[str, bool]:
    found = {
        "pom": False,
        "java": False,
        "kotlin": False,
        "go": False,
        "python": False,
        "tsconfig": False,
        "package": False,
        "gradle": False,
    }
    for dirpath, dirnames, filenames in os_walk(dest):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for name in filenames:
            if name == "pom.xml":
                found["pom"] = True
            elif name == "go.mod":
                found["go"] = True
            elif name in {"pyproject.toml", "requirements.txt", "setup.py"}:
                found["python"] = True
            elif name == "tsconfig.json":
                found["tsconfig"] = True
            elif name == "package.json":
                found["package"] = True
            elif name in GRADLE_FILES:
                found["gradle"] = True
            elif name.endswith(".java"):
                found["java"] = True
            elif name.endswith(".kt"):
                found["kotlin"] = True
            elif name.endswith(".kts") and name not in KOTLIN_SCRIPT_SKIP:
                found["kotlin"] = True
    return found


def os_walk(dest: Path):
    return os.walk(dest)


def detect(dest: Path) -> tuple[list[str], list[str]]:
    found = walk_markers(dest)
    chosen: set[str] = set()
    warnings: list[str] = []
    if found["pom"] and found["java"] and not found["kotlin"]:
        chosen.update(("java", "maven"))
    if found["pom"] and found["kotlin"]:
        chosen.update(("kotlin", "maven"))
        if found["java"]:
            chosen.add("java")
    if found["go"]:
        chosen.add("go")
    if found["python"]:
        chosen.add("python")
    if found["tsconfig"] or found["package"]:
        chosen.add("typescript")
    if found["gradle"]:
        warnings.append("build.gradle encontrado; não há pack gradle neste toolkit")
        if found["java"]:
            chosen.add("java")
        if found["kotlin"]:
            chosen.add("kotlin")
    ordered = [name for name in SUGGEST_ORDER if name in chosen]
    return ordered, warnings


def legacy_signal(dest: Path) -> bool:
    return (dest / ".cursor" / "rules" / "java-hexagonal.mdc").is_file()


def hooks_conflict(dest: Path, manifest: dict | None) -> bool:
    dest_hooks = dest / ".cursor" / "hooks.json"
    if not dest_hooks.is_file():
        return False
    source = (CURSOR / "hooks.json").read_bytes()
    if dest_hooks.read_bytes() == source:
        return False
    owned = bool(manifest and "hooks.json" in manifest.get("files", []))
    return not owned


def prune_empty(path: Path, stop: Path) -> None:
    current = path
    while current != stop and stop in current.parents:
        if not current.is_dir():
            current = current.parent
            continue
        if any(current.iterdir()):
            break
        current.rmdir()
        current = current.parent


def remove_rel(dest_cursor: Path, rel: str) -> None:
    target = dest_cursor / rel
    if target.is_file() or target.is_symlink():
        target.unlink()
        prune_empty(target.parent, dest_cursor)


def copy_map(dest_cursor: Path, mapping: dict[str, Path]) -> None:
    for rel, source in mapping.items():
        target = dest_cursor / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for name in ("model-cost-guard.py", "secret-scan.py", "secret-scan-git.sh"):
        hook = dest_cursor / "hooks" / name
        if hook.is_file():
            hook.chmod(hook.stat().st_mode | 0o111)


def sync_command(args: argparse.Namespace) -> None:
    dest = Path(args.dest).resolve()
    if not dest.is_dir():
        fail(f"destino não existe: {dest}")
    if dest == ROOT:
        fail("o destino é o próprio toolkit")
    if args.apply and not args.detect:
        fail("--apply só vale junto com --detect")
    if args.core_only and args.pack:
        fail("--pack e --core-only juntos são erro")
    if args.detect and (args.pack or args.core_only):
        fail("--detect não combina com --pack nem com --core-only")

    manifest = read_manifest(dest)
    print_suggestion = False
    warnings: list[str] = []

    if args.detect and not args.apply:
        requested, warnings = detect(dest)
        for warning in warnings:
            print(f"aviso: {warning}")
        print(f"sugestão: {listed(requested)}")
        return

    if args.detect and args.apply:
        requested, warnings = detect(dest)
    elif args.core_only:
        requested = []
    elif args.pack:
        requested = list(args.pack)
    elif manifest is not None:
        requested = [str(item) for item in manifest["requested"]]
    else:
        requested = []
        print_suggestion = True
        _, warnings = detect(dest)

    explicit_bypass = bool(args.core_only or "atende" in args.pack)
    if manifest is None and legacy_signal(dest) and not explicit_bypass:
        fail(
            "cópia antiga encontrada (rules/java-hexagonal.mdc). "
            "Rode de novo com --pack atende ou --core-only."
        )
    if hooks_conflict(dest, manifest):
        fail("hooks.json do destino difere do núcleo e não está no manifesto. O sync não sobrescreve.")

    packs = resolve(requested)
    mapping = build_map(packs)
    dest_cursor = dest / ".cursor"
    old_files = set(manifest["files"]) if manifest else set()
    for rel in sorted(old_files - set(mapping)):
        remove_rel(dest_cursor, rel)
    if explicit_bypass and legacy_signal(dest):
        for rel in LEGACY_REL:
            if rel not in mapping:
                remove_rel(dest_cursor, rel)
    copy_map(dest_cursor, mapping)
    files = sorted(mapping)
    write_manifest(dest, requested, packs, files)
    for warning in warnings:
        print(f"aviso: {warning}")
    if print_suggestion:
        suggestion, _ = detect(dest)
        print(f"sugestão: {listed(suggestion)}")
    print(f"pedido: {listed(requested)}")
    print(f"aplicado: {listed(packs)}")
    print(f"synced {ROOT}/.cursor -> {dest}/.cursor")


def check_command(args: argparse.Namespace) -> None:
    dest = Path(args.dest).resolve()
    if not dest.is_dir():
        fail(f"destino não existe: {dest}")
    manifest = read_manifest(dest)
    if manifest is None:
        fail("manifesto ausente: .cursor/minions.json")
    requested = [str(item) for item in manifest["requested"]]
    packs = resolve(requested)
    if manifest["packs"] != packs:
        fail(f"packs do manifesto {manifest['packs']!r} divergem de {packs!r}")
    mapping = build_map(packs)
    files = sorted(mapping)
    if list(manifest["files"]) != files:
        fail("lista de arquivos do manifesto divergiu do toolkit")
    dest_cursor = dest / ".cursor"
    for rel in files:
        target = dest_cursor / rel
        if not target.is_file():
            fail(f"arquivo ausente: {rel}")
        if target.read_bytes() != mapping[rel].read_bytes():
            fail(f"arquivo divergiu: {rel}")
    print("cursor copy matches toolkit")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("command", choices=("sync", "check"))
    parser.add_argument("dest")
    parser.add_argument("--pack", action="append", default=[])
    parser.add_argument("--core-only", action="store_true")
    parser.add_argument("--detect", action="store_true")
    parser.add_argument("--apply", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        if args.command == "sync":
            sync_command(args)
        else:
            if args.pack or args.core_only or args.detect or args.apply:
                fail("check-sync não aceita flags de pack")
            check_command(args)
    except SyncError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
