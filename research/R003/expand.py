"""Collect paired evidence for the second pass, leaving the first sample intact."""
import sys
from pathlib import Path
import runpy
import probe

NEW = """act aria2 asdf autoconf bash black buf chezmoi cmake coreutils curl direnv
dos2unix doxygen findutils fswatch fzf gawk gh git glab gnu-sed gnu-tar go-task
goreleaser graphviz grep gum httpie jq kcov kubectx lefthook license-eye make
markdownlint-cli ncdu ninja overmind pandoc pigz pipx pkgconf plantuml pnpm
pre-commit prettier pv pyenv python-yq rclone restic rsync sevenzip stow
the_silver_searcher tmux trash-cli tree ugrep unzip vale virtualenv watch wget
xz yq zoxide zstd""".split()

if __name__ == "__main__":
    root = Path(__file__).parent
    probe.TARGETS = NEW
    if sys.argv[1] == "upstream":
        runpy.run_path(str(root / "upstream.py"))
    elif sys.argv[1] == "join":
        import collect
        collect.OUT = root / "extended"
        collect.OUT.mkdir(exist_ok=True)
        collect.evidence()
    else:
        probe.scan(sys.argv[1], NEW)
