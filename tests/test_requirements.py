from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_audited_pytorch_versions_match_the_readme_install_commands() -> None:
    pinned = (ROOT / "requirements-torch.txt").read_text(encoding="utf-8").split()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert len(pinned) == 2
    assert f"pip install {' '.join(pinned)} --index-url" in readme
    assert f"pip install {' '.join(f'{item}+cu128' for item in pinned)} --index-url" in readme
