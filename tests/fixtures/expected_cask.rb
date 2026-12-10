cask "farna-control" do
  version "0.4.8"

  on_arm do
    sha256 "7b247602dba0ce98e17cc5e93cbc403701d2f49a32af01512df894fb43d98723"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-arm64.dmg",
        verified: "github.com/farnalabs/farna-control/"
  end
  on_intel do
    sha256 "9fda24c4fff107097a57b016ed9313b778a9edeb2fc63d79d7ab22763822c365"

    url "https://github.com/farnalabs/farna-control/releases/download/bundle-v#{version}/FarnaControl-#{version}-macos-x86_64.dmg",
        verified: "github.com/farnalabs/farna-control/"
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
