class Coord < Formula
  desc "Advisory coordination ledger, Git worktree integrator, and TUI dashboard for coding agents"
  homepage "https://github.com/StudentWeis/coord"
  version "0.3.2"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/coord/releases/download/v0.3.2/coord-v0.3.2-aarch64-apple-darwin.tar.xz"
      sha256 "94f38d7f1a79201a983b61ed046c9d56d34d0fc1aa79e54c2f43ae47c312172a"
    else
      url "https://github.com/StudentWeis/coord/releases/download/v0.3.2/coord-v0.3.2-x86_64-apple-darwin.tar.xz"
      sha256 "6fc74e69e68b956fe6cbade410099f31d0968cde521f10ad35399da1b2c97770"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/StudentWeis/coord/releases/download/v0.3.2/coord-v0.3.2-aarch64-unknown-linux-gnu.tar.xz"
      sha256 "bfa07f649e0a7abad3921b62fb2fa6a14dd4743cd5005bd891181f2e7f3f7a15"
    else
      url "https://github.com/StudentWeis/coord/releases/download/v0.3.2/coord-v0.3.2-x86_64-unknown-linux-gnu.tar.xz"
      sha256 "86d845331dd2f00642062c845365943d633ed96c1ef50ea29f3ae730ae455bec"
    end
  end

  def install
    bin.install "coord"
    bash_completion.install "completions/coord.bash" => "coord" if File.exist?("completions/coord.bash")
    zsh_completion.install "completions/_coord" if File.exist?("completions/_coord")
    fish_completion.install "completions/coord.fish" if File.exist?("completions/coord.fish")
    pkgshare.install "skills/coord"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/coord --version")
  end
end
