class Dvdnavtex < Formula
  desc "Extract DVD-Video titles into VOB files and count navigation packets"
  homepage "https://github.com/CraigWatt/dvdnavtex"
  url "https://github.com/CraigWatt/dvdnavtex/archive/refs/tags/v0.3.8.tar.gz"
  sha256 "3d809668bbf32bf35b9aac78f2e6fe0632142dcf1727641927fb5ea77c17d09d"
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
