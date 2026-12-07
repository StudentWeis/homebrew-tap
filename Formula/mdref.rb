class Mdref < Formula
  desc "Find and update Markdown file references"
  homepage "https://github.com/StudentWeis/mdref"
  version "0.5.2"
  license "MIT"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.2/mdref-aarch64-apple-darwin.tar.xz"
      sha256 "9772b71364de77a373fdfa1fd3f1b85526543980fb3cc427df7aa4a4f512a57d"
    else
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.2/mdref-x86_64-apple-darwin.tar.xz"
      sha256 "d567d66195f8bb089d8ab352d0294273d9a47557bf08f53c41fa1a2c3a9fc19a"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.2/mdref-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "baef354bc6c66006354361ce6637d3668912b38fea31930564619c332d13bd20"
    else
      url "https://github.com/StudentWeis/mdref/releases/download/0.5.2/mdref-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "486f09c27d3321fe8b8b8c86b227bea41c1403f42056b86f162af27134d1a1d6"
    end
  end

  def install
    bin.install "mdref"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/mdref --version")
  end
end
