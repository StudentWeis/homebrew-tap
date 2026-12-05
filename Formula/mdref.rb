class Mdref < Formula
  desc "Find and update Markdown file references"
  homepage "https://github.com/StudentWeis/mdref"
  version "0.5.1"
  license "MIT"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.1/mdref-aarch64-apple-darwin.tar.xz"
      sha256 "2adb8b2609a447aaee7fc115762ddf08f9d5728f10d30ad3edfd9ee86e3ccdd7"
    else
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.1/mdref-x86_64-apple-darwin.tar.xz"
      sha256 "2a4878e52f4f3a60ae4f0705cdbf653208036a9b9c98e0a57d81b0a2764fd1fd"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.1/mdref-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "0eb9695802c3c4cf10dbe581a888f015910216731cd38a1190e73465651ca55d"
    else
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.1/mdref-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "b48b5836395ef01625fa217d65f9d6f7eb772a87688e3cf34ac38f8043cc09f7"
    end
  end

  def install
    bin.install "mdref"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/mdref --version")
  end
end
