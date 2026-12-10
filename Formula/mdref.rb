class Mdref < Formula
  desc "Find and update Markdown file references"
  homepage "https://github.com/StudentWeis/mdref"
  version "0.6.0"
  license "MIT"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/mdref/releases/download/0.6.0/mdref-aarch64-apple-darwin.tar.xz"
      sha256 "0c8bf1620200e6c428eede3a2505c10e071dfb1a17130dfb8d85fe25efd7c411"
    else
      url "https://github.com/StudentWeis/mdref/releases/download/0.6.0/mdref-x86_64-apple-darwin.tar.xz"
      sha256 "13e59d639a0f1f15350dd36f95fc363fd16b11da632649b24e6e61ec8c704533"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/mdref/releases/download/0.6.0/mdref-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "901aa436ca2e947e2a0e0fd2dbda6afd45f9baaf325eba90d584fae4c1672a76"
    else
      url "https://github.com/StudentWeis/mdref/releases/download/0.6.0/mdref-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "8287ac15cbf54cc010fdbd7c7f3ec9bff6ae87cb2eb42780c4015f4db9904b01"
    end
  end

  def install
    bin.install "mdref"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/mdref --version")
  end
end
