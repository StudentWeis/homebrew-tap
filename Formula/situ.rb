class Situ < Formula
  desc "Reconcile user configuration across platforms"
  homepage "https://github.com/StudentWeis/situ"
  version "0.3.2"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/situ/releases/download/v0.3.2/situ-v0.3.2-aarch64-apple-darwin.tar.xz"
      sha256 "f3ce8a7f961f461949b9fe8004b64e280c72cab4b0fb00ae20c0bb5c4448f12f"
    else
      url "https://github.com/StudentWeis/situ/releases/download/v0.3.2/situ-v0.3.2-x86_64-apple-darwin.tar.xz"
      sha256 "5014ff0071f1c0a99deb35802c4d03ee94516de769dd2d50ddc6a91cae58b1be"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/situ/releases/download/v0.3.2/situ-v0.3.2-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "6fbc40c2db04b0936c92b45f610530c68b9bb87ecbd4f418b66a81a219a53089"
    else
      url "https://github.com/StudentWeis/situ/releases/download/v0.3.2/situ-v0.3.2-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "7f1bdfbec861864a9a38eeb3b7b67ba955c1c07d8ecea9e9424c6d621b0105c8"
    end
  end

  def install
    bin.install "situ"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/situ --version")
  end
end
