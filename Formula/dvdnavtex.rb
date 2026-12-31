class Dvdnavtex < Formula
  desc "Extract DVD-Video titles into VOB files and count navigation packets"
  homepage "https://github.com/CraigWatt/dvdnavtex"
  # Three commits after v0.3.6, which predates the build fix.
  url "https://github.com/CraigWatt/dvdnavtex/archive/657287561df9f80f6c5865ad646e9904f6b283f1.tar.gz"
  version "0.3.6.3"
  sha256 "9400f2b696c3b4369f8382e0d6beefa688f02b1fcddbfc8e97d1c236f959a35f"
  head "https://github.com/CraigWatt/dvdnavtex.git", branch: "main"

  depends_on "pkgconf" => :build
  depends_on "libdvdread"

  def install
    system "make", "build"
    bin.install "dvdnavtex"
  end

  test do
    assert_match "Usage:", shell_output("#{bin}/dvdnavtex 2>&1", 1)
    mkdir "empty" do
      assert_match "Cannot read DVD title table", shell_output("#{bin}/dvdnavtex . 2>&1", 1)
      assert_empty Dir["*.vob"]
    end
  end
end
