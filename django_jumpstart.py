import argparse
import keyword
import os
import re
import secrets
import string
import sys
from pathlib import Path


__version__ = "0.0.3.1"

EXCLUDED_DIRS = {
    ".git",
    ".pytest_cache",
    "__pycache__",
    ".data",
    ".venv",
    "venv",
    "env",
    "build",
    "dist",
    "node_modules",
}

EXCLUDED_FILES = {
    "Django-Jumpstart-Readme.md",
    "Readme.md",
    "Makefile",
    "django_jumpstart.py",
    ".env",
}

IDENTIFIER_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def generate_secret_key():
    c = string.ascii_letters + string.digits + string.punctuation
    secret_key = ''.join(secrets.choice(c) for i in range(67))

    if not os.path.exists('.env'):
        with open('.env', 'w') as f_env:
            f_env.write(f'SECRET_KEY="{secret_key}"\n')

        return

    new_env = list()

    with open('.env', 'r') as f_env:
        for line in f_env:
            if "SECRET_KEY=" in line:
                existing_key = line.split('SECRET_KEY=')[1]

                if existing_key.split():
                    return

                line = f'SECRET_KEY="{secret_key}"\n'

            new_env.append(line)

    with open('.env', 'w') as f_env:
        f_env.writelines(new_env)


def to_camel_case(name: str) -> str:
    return "".join(part.capitalize() for part in name.split("_") if part)


def validate_identifier(name: str, label: str, placeholder: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise ValueError(f"{label} cannot be empty.")
    if not IDENTIFIER_RE.fullmatch(cleaned):
        raise ValueError(
            f"{label} '{cleaned}' must be lowercase snake_case "
            "(start with a letter and contain only a-z, 0-9, and _)."
        )
    if keyword.iskeyword(cleaned):
        raise ValueError(f"{label} '{cleaned}' cannot be a Python keyword.")
    if cleaned == placeholder:
        raise ValueError(f"{label} must be different from placeholder '{placeholder}'.")
    return cleaned


def prompt_identifier(label: str, example: str, placeholder: str) -> str:
    while True:
        raw = input(f"Enter lowercase {label} (e.g. {example}): ")
        try:
            return validate_identifier(raw, label, placeholder)
        except ValueError as exc:
            print(f"Invalid {label}: {exc}")


def should_skip_dir(dir_name: str) -> bool:
    return dir_name in EXCLUDED_DIRS or dir_name.endswith(".egg-info")


def replace_in_files(root: Path, replacements: list[tuple[str, str]]) -> list[Path]:
    updated_files: list[Path] = []

    for current_dir, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not should_skip_dir(d)]
        current_path = Path(current_dir)

        for filename in filenames:
            if filename in EXCLUDED_FILES:
                continue

            file_path = current_path / filename
            if file_path.is_symlink():
                continue

            try:
                original = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue

            updated = original
            for old, new in replacements:
                updated = updated.replace(old, new)

            if updated != original:
                file_path.write_text(updated, encoding="utf-8")
                updated_files.append(file_path.relative_to(root))

    return updated_files


def rename_directories(root: Path, project_name: str, app_name: str) -> list[tuple[Path, Path]]:
    candidates = [
        (root / "tests" / "tests_app_name", root / "tests" / f"tests_{app_name}"),
        (root / "project_name", root / project_name),
        (root / "app_name", root / app_name),
    ]

    for src, dst in candidates:
        if src.exists() and dst.exists():
            raise FileExistsError(f"Cannot rename '{src}' to '{dst}': destination already exists.")

    renamed: list[tuple[Path, Path]] = []
    for src, dst in candidates:
        if src.exists():
            src.rename(dst)
            renamed.append((src.relative_to(root), dst.relative_to(root)))

    return renamed


def run_setup(project: str | None = None, app: str | None = None) -> None:
    root = Path.cwd()

    if project is not None:
        project_lower = validate_identifier(project, "project name", "project_name")
    else:
        project_lower = prompt_identifier("project name", "my_project", "project_name")

    if app is not None:
        app_lower = validate_identifier(app, "app name", "app_name")
    else:
        while True:
            app_lower = prompt_identifier("app name", "my_app", "app_name")
            if app_lower != project_lower:
                break
            print("Invalid app name: app name must be different from project name.")

    if app_lower == project_lower:
        raise ValueError("Project name and app name must be different.")

    replacements = [
        ("project_name", project_lower),
        ("PROJECT_NAME", project_lower.upper()),
        ("ProjectName", to_camel_case(project_lower)),
        ("app_name", app_lower),
        ("APP_NAME", app_lower.upper()),
        ("AppName", to_camel_case(app_lower)),
    ]

    updated_files = replace_in_files(root, replacements)
    renamed_dirs = rename_directories(root, project_lower, app_lower)
    generate_secret_key()

    print(f"Configured project '{project_lower}' and app '{app_lower}':")
    for src, dst in renamed_dirs:
        print(f"  Renamed directory: {src} -> {dst}")
    print(f"  Updated references in {len(updated_files)} file(s).")
    print("  Ensured .env contains SECRET_KEY.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Django Jumpstart project utility")
    subparsers = parser.add_subparsers(dest="command")

    setup_parser = subparsers.add_parser(
        "setup",
        help="Rename template project/app references and generate .env with SECRET_KEY",
    )
    setup_parser.add_argument("--project", help="Lowercase snake_case project name")
    setup_parser.add_argument("--app", help="Lowercase snake_case app name")

    args = parser.parse_args()
    print(f"Django Jumpstart: {__version__}")

    if args.command == "setup":
        try:
            run_setup(project=args.project, app=args.app)
        except (ValueError, FileExistsError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        generate_secret_key()


if __name__ == '__main__':
    main()
