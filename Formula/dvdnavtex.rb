class Dvdnavtex < Formula
  desc "Extract DVD-Video titles into VOB files and count navigation packets"
  homepage "https://github.com/CraigWatt/dvdnavtex"
  url "https://github.com/CraigWatt/dvdnavtex/archive/refs/tags/v0.3.9.tar.gz"
  sha256 "c259c1f83bc40f808f7fd1e9f66fe8f379e500cd0169bed04c3f82ed262edf2d"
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
