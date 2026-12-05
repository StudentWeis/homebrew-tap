class Situ < Formula
  desc "Reconcile user configuration across platforms"
  homepage "https://github.com/StudentWeis/situ"
  version "0.2.0"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/situ/releases/download/v0.2.0/situ-v0.2.0-aarch64-apple-darwin.tar.xz"
      sha256 "4674084ff71ffc86a66760f5ec517a9ec28add85a4f3d826a087ebbd5d6d9f35"
    else
      url "https://github.com/StudentWeis/situ/releases/download/v0.2.0/situ-v0.2.0-x86_64-apple-darwin.tar.xz"
      sha256 "5e6aba93a54f4ceb7206486e19c1d094689a00cd84265f2988e18de9daef3730"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/situ/releases/download/v0.2.0/situ-v0.2.0-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "a0d9135ee8ce9e7c9ce0f9c137eaacbae269f2bb1e717cf0538d1279be6d40bc"
    else
      url "https://github.com/StudentWeis/situ/releases/download/v0.2.0/situ-v0.2.0-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "a7904121f2066429a599f08ead206acedfa677ae0cd7e67817b2cc54c1f12e2c"
    end
  end

  def install
    bin.install "situ"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/situ --version")
  end
end
