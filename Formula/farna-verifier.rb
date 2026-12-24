class FarnaVerifier < Formula
  desc "Verify Farna Control evidence packs offline"
  homepage "https://farna.dev/verifier/"
  version "1.2.0"

  on_macos do
    on_arm do
      url "https://github.com/farnalabs/farna-control/releases/download/verifier-v#{version}/farna-verifier-#{version}-macos-arm64"
      sha256 "64af0f162ae9dfb3d96515f6f7e0dec5851f512c7a586e9e7125f1e012c2c3dd"
    end
    on_intel do
      url "https://github.com/farnalabs/farna-control/releases/download/verifier-v#{version}/farna-verifier-#{version}-macos-x64"
      sha256 "a51d382faf78ce2c8587ad8d5b6d57a9efc254083193320a1817585fa2980930"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/farnalabs/farna-control/releases/download/verifier-v#{version}/farna-verifier-#{version}-linux-arm64"
      sha256 "f8a6fa95f344b706616d2aa6f866aaaf56e062cc01970be3aa8e97e2459bc43e"
    end
    on_intel do
      url "https://github.com/farnalabs/farna-control/releases/download/verifier-v#{version}/farna-verifier-#{version}-linux-x86_64"
      sha256 "3e810508d7985c41337b2971da147dccb7e58643ecf78d5769c978969881c6fa"
    end
  end

  livecheck do
    url "https://github.com/farnalabs/farna-control/releases"
    regex(/verifier-v?(\d+(?:\.\d+)+)/i)
    strategy :page_match
  end

  def install
    if OS.mac? && Hardware::CPU.arm?
      bin.install "farna-verifier-#{version}-macos-arm64" => "farna-verifier"
    elsif OS.mac?
      bin.install "farna-verifier-#{version}-macos-x64" => "farna-verifier"
    elsif Hardware::CPU.arm?
      bin.install "farna-verifier-#{version}-linux-arm64" => "farna-verifier"
    else
      bin.install "farna-verifier-#{version}-linux-x86_64" => "farna-verifier"
    end
  end

  test do
    assert_predicate bin/"farna-verifier", :executable?
  end
end
