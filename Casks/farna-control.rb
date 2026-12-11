cask "farna-control" do
  version "0.4.9"

  on_arm do
    sha256 "1890085e227f5e317b23682e3adbbcd8b4f00399cd74bc9848809303f71477d4"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-arm64.dmg"
  end
  on_intel do
    sha256 "961b951361d27f35a1ab2df809a1af2e68dc9dfc76d0890ef53a8297429d9c04"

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
