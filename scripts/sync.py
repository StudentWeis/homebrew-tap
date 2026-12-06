"""Render the tap's formulae and casks from public stable GitHub releases."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = r"((?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2})"
SHA256_DIGEST_RE = re.compile(r"sha256:([0-9a-f]{64})")
VERSION_LINE_RE = re.compile(r'^\s*version "([0-9]+\.[0-9]+\.[0-9]+)"$', re.M)
SHA256_VALUE_RE = re.compile(r'"([0-9a-f]{64})"')


@dataclass(frozen=True)
class FormulaSpec:
    name: str
    desc: str
    license_expr: str
    tag_prefix: str
    asset_stem_with_tag: bool
    install_extras: tuple[str, ...] = ()

    @property
    def target_relpath(self) -> str:
        return f"Formula/{self.name}.rb"


FORMULAE: dict[str, FormulaSpec] = {
    "coord": FormulaSpec(
        name="coord",
        desc="Coordination ledger, Git worktree integrator, and TUI for coding agents",
        license_expr='any_of: ["MIT", "Apache-2.0"]',
        tag_prefix="v",
        asset_stem_with_tag=True,
        install_extras=(
            'bash_completion.install "completions/coord.bash" => "coord" if File.exist?("completions/coord.bash")',
            'zsh_completion.install "completions/_coord" if File.exist?("completions/_coord")',
            'fish_completion.install "completions/coord.fish" if File.exist?("completions/coord.fish")',
            'pkgshare.install "skills/coord"',
        ),
    ),
    "situ": FormulaSpec(
        name="situ",
        desc="Reconcile user configuration across platforms",
        license_expr='any_of: ["MIT", "Apache-2.0"]',
        tag_prefix="v",
        asset_stem_with_tag=True,
    ),
    "mdref": FormulaSpec(
        name="mdref",
        desc="Find and update Markdown file references",
        license_expr='"MIT"',
        tag_prefix="",
        asset_stem_with_tag=False,
    ),
}

CASK_PROJECTS = ("ropy",)
ALL_PROJECTS = (*FORMULAE.keys(), *CASK_PROJECTS)


@dataclass(frozen=True)
class SyncResult:
    project: str
    target_relpath: str
    version: str
    tag: str
    commit_message: str
    content: str


def fetch_latest_release(name: str) -> dict:
    output = subprocess.check_output(
        ["gh", "api", f"repos/StudentWeis/{name}/releases/latest"],
        text=True,
    )
    return json.loads(output)


def parse_semver(value: str) -> tuple[int, int, int]:
    parts = value.split(".")
    if len(parts) != 3:
        raise ValueError(f"Invalid semantic version: {value}")
    return (int(parts[0]), int(parts[1]), int(parts[2]))


def parse_stable_release(name: str, release: dict, tag_prefix: str) -> tuple[str, str, dict[str, str | None]]:
    tag = release.get("tag_name") or ""
    match = re.fullmatch(re.escape(tag_prefix) + SEMVER_RE, tag)
    if release.get("draft") or release.get("prerelease") or not match:
        raise ValueError(f"Not a stable {name} release: {tag}")
    assets: dict[str, str | None] = {}
    for asset in release.get("assets", []):
        asset_name = asset["name"]
        if asset_name in assets:
            raise ValueError(f"Duplicate release asset for {name}: {asset_name}")
        assets[asset_name] = asset.get("digest")
    return match[1], tag, assets


def require_sha256(assets: dict[str, str | None], filename: str) -> str:
    if filename not in assets:
        raise ValueError(f"Missing release asset: {filename}")
    digest = assets[filename] or ""
    match = SHA256_DIGEST_RE.fullmatch(digest)
    if not match:
        raise ValueError(f"Missing or invalid SHA-256 digest: {filename}")
    return match[1]


def render_formula(spec: FormulaSpec, release: dict) -> SyncResult:
    version, tag, assets = parse_stable_release(spec.name, release, spec.tag_prefix)
    platforms = []
    for os_name, triple in [("macos", "apple-darwin"), ("linux", "unknown-linux-gnu")]:
        lines = [f"  on_{os_name} do", "    if Hardware::CPU.arm?"]
        for cpu in ["aarch64", "x86_64"]:
            stem = f"{spec.name}-{tag}" if spec.asset_stem_with_tag else spec.name
            filename = f"{stem}-{cpu}-{triple}.tar.xz"
            sha256 = require_sha256(assets, filename)
            if cpu == "x86_64":
                lines.append("    else")
            lines.extend([
                f'      url "https://github.com/StudentWeis/{spec.name}/releases/download/{tag}/{filename}"',
                f'      sha256 "{sha256}"',
            ])
        platforms.append("\n".join(lines + ["    end", "  end"]))
    blocks = "\n\n".join(platforms)
    install_lines = [f'    bin.install "{spec.name}"', *(f"    {line}" for line in spec.install_extras)]
    install_block = "\n".join(install_lines)
    content = f'''class {spec.name.capitalize()} < Formula
  desc "{spec.desc}"
  homepage "https://github.com/StudentWeis/{spec.name}"
  version "{version}"
  license {spec.license_expr}

{blocks}

  def install
{install_block}
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/{spec.name} --version")
  end
end
'''
    return SyncResult(
        project=spec.name,
        target_relpath=spec.target_relpath,
        version=version,
        tag=tag,
        commit_message=f"Update {spec.name} formula to {tag}",
        content=content,
    )


def render_ropy_cask(release: dict) -> SyncResult:
    version, tag, assets = parse_stable_release("ropy", release, "")
    arm_sha = require_sha256(assets, "ropy-aarch64-apple-darwin.dmg")
    intel_sha = require_sha256(assets, "ropy-x86_64-apple-darwin.dmg")
    content = f'''cask "ropy" do
  arch arm: "aarch64", intel: "x86_64"

  version "{version}"
  sha256 arm:   "{arm_sha}",
         intel: "{intel_sha}"

  url "https://github.com/StudentWeis/ropy/releases/download/#{{version}}/ropy-#{{arch}}-apple-darwin.dmg"
  name "Ropy"
  desc "Clipboard manager built with Rust and GPUI"
  homepage "https://github.com/StudentWeis/ropy"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on :macos

  app "Ropy.app"

  # Cask moves the bundle to /Applications, outside the Homebrew prefix.
  # Keep the marker until a Ropy release with Caskroom symlink detection ships.
  postflight_steps do
    touch "Ropy.app/Contents/.ropy-managed", base: :appdir
    # Unsigned releases: clear only this installed bundle's download quarantine.
    # A missing attribute is harmless; other failures remain visible on stderr.
    run "/usr/bin/xattr",
        args:         ["-r", "-d", "com.apple.quarantine", "{{{{appdir}}}}/Ropy.app"],
        must_succeed: true
  end

  uninstall quit: "com.ropy.app"
end
'''
    return SyncResult(
        project="ropy",
        target_relpath="Casks/ropy.rb",
        version=version,
        tag=tag,
        commit_message=f"Update ropy cask to {tag}",
        content=content,
    )


def render_project(name: str, release: dict) -> SyncResult:
    if name in FORMULAE:
        return render_formula(FORMULAE[name], release)
    if name == "ropy":
        return render_ropy_cask(release)
    raise ValueError(f"Unknown project: {name}")


def validate_transition(name: str, previous: str, version: str, rendered: str) -> None:
    match = VERSION_LINE_RE.search(previous)
    if not match:
        raise ValueError(f"Cannot determine existing version for {name}")
    old = match[1]
    if parse_semver(old) > parse_semver(version):
        raise ValueError(f"Refusing to downgrade {name} {old} to {version}")
    old_hashes = SHA256_VALUE_RE.findall(previous)
    new_hashes = SHA256_VALUE_RE.findall(rendered)
    if not new_hashes:
        raise ValueError(f"Rendered {name} contains no SHA-256 digests")
    if old == version and old_hashes != new_hashes:
        raise ValueError(f"Checksums changed for {name} {version}; inspect the release")


def sync_projects(
    projects: list[str],
    root: Path = ROOT,
    fetcher: Callable[[str], dict] = fetch_latest_release,
) -> list[SyncResult]:
    results: list[SyncResult] = []
    for name in projects:
        result = render_project(name, fetcher(name))
        path = root / result.target_relpath
        if path.exists():
            validate_transition(name, path.read_text(encoding="utf-8"), result.version, result.content)
        results.append(result)
    for result in results:
        path = root / result.target_relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(result.content, encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", choices=ALL_PROJECTS)
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    if args.github_output and not args.project:
        parser.error("--github-output requires --project")
    targets = [args.project] if args.project else list(ALL_PROJECTS)
    results = sync_projects(targets)
    if args.github_output:
        result = results[0]
        with args.github_output.open("a", encoding="utf-8") as stream:
            stream.write(f"target={result.target_relpath}\n")
            stream.write(f"version={result.version}\n")
            stream.write(f"tag={result.tag}\n")
            stream.write(f"commit_message={result.commit_message}\n")


if __name__ == "__main__":
    main()
