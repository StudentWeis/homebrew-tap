"""Behavioral tests for Homebrew formula and cask synchronization."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "sync.py"


def load_sync_module():
    spec = importlib.util.spec_from_file_location("tap_sync", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def cli_release(name: str, tag: str, *, stem_with_tag: bool, draft: bool = False, prerelease: bool = False) -> dict:
    stem = f"{name}-{tag}" if stem_with_tag else name
    targets = [
        ("aarch64-apple-darwin", "1"),
        ("x86_64-apple-darwin", "2"),
        ("aarch64-unknown-linux-gnu", "3"),
        ("x86_64-unknown-linux-gnu", "4"),
    ]
    return {
        "tag_name": tag,
        "draft": draft,
        "prerelease": prerelease,
        "assets": [
            {"name": f"{stem}-{target}.tar.xz", "digest": f"sha256:{digit * 64}"}
            for target, digit in targets
        ],
    }


def ropy_release(tag: str = "0.7.3", *, arm: str = "a", intel: str = "b", draft: bool = False, prerelease: bool = False) -> dict:
    return {
        "tag_name": tag,
        "draft": draft,
        "prerelease": prerelease,
        "assets": [
            {"name": "ropy-aarch64-apple-darwin.dmg", "digest": f"sha256:{arm * 64}"},
            {"name": "ropy-x86_64-apple-darwin.dmg", "digest": f"sha256:{intel * 64}"},
        ],
    }


class TapSyncTests(unittest.TestCase):
    def setUp(self):
        self.sync = load_sync_module()

    def test_formula_descriptions_respect_homebrew_length_limit(self):
        for name, spec in self.sync.FORMULAE.items():
            with self.subTest(project=name):
                self.assertLess(len(spec.desc), 80)

    def test_render_coord_formula_includes_completions_and_skill(self):
        result = self.sync.render_project("coord", cli_release("coord", "v0.3.2", stem_with_tag=True))
        self.assertEqual(result.target_relpath, "Formula/coord.rb")
        self.assertEqual(result.commit_message, "Update coord formula to v0.3.2")
        self.assertIn('version "0.3.2"', result.content)
        self.assertIn("coord-v0.3.2-aarch64-apple-darwin.tar.xz", result.content)
        self.assertIn('sha256 "' + "1" * 64 + '"', result.content)
        self.assertIn('bash_completion.install "completions/coord.bash" => "coord"', result.content)
        self.assertIn('zsh_completion.install "completions/_coord"', result.content)
        self.assertIn('fish_completion.install "completions/coord.fish"', result.content)
        self.assertIn('pkgshare.install "skills/coord"', result.content)

    def test_render_mdref_formula_uses_unprefixed_tag_and_plain_stem(self):
        result = self.sync.render_project("mdref", cli_release("mdref", "0.5.1", stem_with_tag=False))
        self.assertEqual(result.target_relpath, "Formula/mdref.rb")
        self.assertIn("releases/download/0.5.1/mdref-aarch64-apple-darwin.tar.xz", result.content)
        self.assertNotIn("pkgshare.install", result.content)

    def test_render_ropy_cask_uses_published_digests_and_quarantine_cleanup(self):
        result = self.sync.render_project("ropy", ropy_release("0.7.3", arm="a", intel="b"))
        self.assertEqual(result.target_relpath, "Casks/ropy.rb")
        self.assertEqual(result.commit_message, "Update ropy cask to 0.7.3")
        self.assertIn('arm:   "' + "a" * 64 + '"', result.content)
        self.assertIn('intel: "' + "b" * 64 + '"', result.content)
        self.assertIn('run "/usr/bin/xattr",', result.content)
        self.assertIn('args:         ["-r", "-d", "com.apple.quarantine", "{{appdir}}/Ropy.app"]', result.content)
        self.assertIn("must_succeed: true", result.content)
        self.assertNotIn(".ropy-managed", result.content)
        self.assertNotIn("auto_updates true", result.content)
        self.assertNotIn("sudo:", result.content)

    def test_rejects_draft_prerelease_and_invalid_tags(self):
        cases = [
            ("coord", cli_release("coord", "v0.3.2", stem_with_tag=True, draft=True)),
            ("coord", cli_release("coord", "v0.3.2", stem_with_tag=True, prerelease=True)),
            ("coord", cli_release("coord", "0.3.2", stem_with_tag=True)),
            ("ropy", ropy_release("v0.7.3")),
            ("ropy", ropy_release("0.7.4-beta.1")),
            ("ropy", ropy_release('0.7.3"')),
        ]
        for project, release in cases:
            with self.subTest(project=project, tag=release["tag_name"]):
                with self.assertRaises(ValueError):
                    self.sync.render_project(project, release)

    def test_rejects_missing_or_invalid_digest(self):
        release = ropy_release("0.7.3")
        release["assets"][1]["digest"] = None
        with self.assertRaises(ValueError):
            self.sync.render_project("ropy", release)

    def test_refuses_downgrade_and_same_version_digest_mutation_for_formula_and_cask(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.sync.sync_projects(
                ["coord", "ropy"],
                root=root,
                fetcher=lambda name: cli_release("coord", "v0.3.2", stem_with_tag=True)
                if name == "coord"
                else ropy_release("0.7.3"),
            )

            with self.assertRaisesRegex(ValueError, "downgrade"):
                self.sync.sync_projects(
                    ["coord"],
                    root=root,
                    fetcher=lambda _: cli_release("coord", "v0.3.1", stem_with_tag=True),
                )

            with self.assertRaisesRegex(ValueError, "downgrade"):
                self.sync.sync_projects(
                    ["ropy"],
                    root=root,
                    fetcher=lambda _: ropy_release("0.7.2"),
                )

            mutated_cli = cli_release("coord", "v0.3.2", stem_with_tag=True)
            mutated_cli["assets"][0]["digest"] = "sha256:" + "9" * 64
            with self.assertRaisesRegex(ValueError, "Checksums changed"):
                self.sync.sync_projects(["coord"], root=root, fetcher=lambda _: mutated_cli)

            with self.assertRaisesRegex(ValueError, "Checksums changed"):
                self.sync.sync_projects(
                    ["ropy"],
                    root=root,
                    fetcher=lambda _: ropy_release("0.7.3", arm="f", intel="b"),
                )

    def test_sync_all_or_nothing_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bad_ropy = ropy_release("0.7.3")
            bad_ropy["assets"].pop()

            with self.assertRaises(ValueError):
                self.sync.sync_projects(
                    ["situ", "ropy"],
                    root=root,
                    fetcher=lambda name: cli_release("situ", "v0.2.0", stem_with_tag=True)
                    if name == "situ"
                    else bad_ropy,
                )

            self.assertFalse((root / "Formula/situ.rb").exists())
            self.assertFalse((root / "Casks/ropy.rb").exists())


if __name__ == "__main__":
    unittest.main()
