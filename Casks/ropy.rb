cask "ropy" do
  arch arm: "aarch64", intel: "x86_64"

  version "0.7.4"
  sha256 arm:   "bbce0d30a3571072d7b52286e82b4385eca0cbecdcd7aa7d5f632751cb4111f2",
         intel: "f0163869d9c49ae877d5a9af59cbe604edf3f5b22bb9a5ed29274e48e558b5a7"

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
