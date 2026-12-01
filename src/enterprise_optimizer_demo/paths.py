from pathlib import Path


def _find_project_root() -> Path:
    package_root = Path(__file__).resolve().parents[2]
    current = Path.cwd().resolve()
    for candidate in (current, *current.parents, package_root):
        if (candidate / "demo" / "scenario_responses.json").is_file():
            return candidate
    return package_root


PROJECT_ROOT = _find_project_root()

