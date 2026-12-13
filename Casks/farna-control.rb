cask "farna-control" do
  version "0.4.10"

  on_arm do
    sha256 "fec4fb5607d3b13f732f7f0c75c47da5e807a627be8595a384017d875fed4c7c"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-arm64.dmg"
  end
  on_intel do
    sha256 "2c3d9b8645a6cb7e595572befc43436e95ecdbe6bde8d859ad1f1b88f8fe2f18"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-x86_64.dmg"
  end

  name "Farna Control"
  desc "Agent governance platform for agentic SDLC pipelines"
  homepage "https://farna.dev/"

  livecheck do
    url "https://github.com/farnalabs/farna-control/releases"
    regex(/bundle-v?(\d+(?:\.\d+)+)/i)
    strategy :page_match
  end

  depends_on :macos

  app "Farna Control.app"

  uninstall launchctl: "dev.farna.control.launcher",
            quit:      "dev.farna.control"

  zap trash: "~/Library/Application Support/Farna Control"
end
