"""Render the tap's binary formulae from public stable GitHub releases."""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    "situ": ("Reconcile user configuration across platforms", 'any_of: ["MIT", "Apache-2.0"]', "v"),
    "mdref": ("Find and update Markdown file references", '"MIT"', ""),
}


def formula(name, desc, license_expr, prefix):
    release = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/StudentWeis/{name}/releases/latest"], text=True
    ))
    tag = release["tag_name"]
    match = re.fullmatch(prefix + r"((?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2})", tag)
    if release["draft"] or release["prerelease"] or not match:
        raise ValueError(f"Not a stable {name} release: {tag}")
    version = match[1]
    assets = {a["name"]: a["digest"] for a in release["assets"]}
    platforms = []
    for os, triple in [("macos", "apple-darwin"), ("linux", "unknown-linux-gnu")]:
        lines = [f"  on_{os} do", "    if Hardware::CPU.arm?"]
        for cpu in ["aarch64", "x86_64"]:
            stem = f"situ-{tag}" if name == "situ" else name
            filename = f"{stem}-{cpu}-{triple}.tar.xz"
            digest = assets[filename]
            if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest or ""):
                raise ValueError(f"Missing SHA-256 for {filename}")
            if cpu == "x86_64":
                lines.append("    else")
            lines.extend([
                f'      url "https://github.com/StudentWeis/{name}/releases/download/{tag}/{filename}"',
                f'      sha256 "{digest[7:]}"',
            ])
        platforms.append("\n".join(lines + ["    end", "  end"]))
    blocks = "\n\n".join(platforms)
    return version, f'''class {name.capitalize()} < Formula
  desc "{desc}"
  homepage "https://github.com/StudentWeis/{name}"
  version "{version}"
  license {license_expr}

{blocks}

  def install
    bin.install "{name}"
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/{name} --version")
  end
end
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", choices=PROJECTS)
    project = parser.parse_args().project
    updates = {}
    for name in ([project] if project else PROJECTS):
        version, rendered = formula(name, *PROJECTS[name])
        path = ROOT / "Formula" / f"{name}.rb"
        if path.exists():
            previous = path.read_text()
            old = re.search(r'^  version "([0-9.]+)"$', previous, re.M)[1]
            if tuple(map(int, old.split("."))) > tuple(map(int, version.split("."))):
                raise ValueError(f"Refusing to downgrade {name} {old} to {version}")
            if old == version and re.findall(r'sha256 "([^"]+)"', previous) != re.findall(r'sha256 "([^"]+)"', rendered):
                raise ValueError(f"Checksums changed for {name} {version}; inspect the release")
        updates[path] = rendered
    for path, content in updates.items():
        path.write_text(content)


if __name__ == "__main__":
    main()
