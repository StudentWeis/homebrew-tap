cask "ropy" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.7.3"
  sha256 arm:   "c38c2cf77f1b09cb4ef8df39d5f85269aac40bff13ea70a909edad6f30914431",
         intel: "06a154bbf33dc1f5682edf172e57d467f20ecc8fd79bab77f0271456786386f7"

  url "https://github.com/StudentWeis/ropy/releases/download/#{version}/ropy-#{arch}-apple-darwin.dmg"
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
        args:         ["-r", "-d", "com.apple.quarantine", "{{appdir}}/Ropy.app"],
        must_succeed: true
  end

  uninstall quit: "com.ropy.app"
end
