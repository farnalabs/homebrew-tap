cask "farna-control" do
  version "0.4.6"

  on_arm do
    sha256 "bfe233dc6ffd9fe4472a5812ef4c8d02037f37fa04669fe4694ff04ad4bedfe5"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-arm64.dmg"
  end
  on_intel do
    sha256 "46d0bf960db2f4298366359b2a2ab3e8eac1a6b646a5380ecbdfb91aa060b3cc"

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
