class Dvdnavtex < Formula
  desc "Extract DVD-Video titles into VOB files and count navigation packets"
  homepage "https://github.com/CraigWatt/dvdnavtex"
  url "https://github.com/CraigWatt/dvdnavtex/archive/refs/tags/v0.4.0.tar.gz"
  sha256 "aef0272ea9e0d4413f700e8cfd50cedcccd408ef19eaf89b382a413b60173f66"
  license "GPL-2.0-or-later"
  revision 1
  head "https://github.com/CraigWatt/dvdnavtex.git", branch: "main"

  depends_on "pkgconf" => :build
  depends_on "libdvdread"

  def install
    system "make", "install", "PREFIX=#{prefix}"
  end

  test do
    assert_path_exists man1/"dvdnavtex.1"
    assert_match "Usage:", shell_output("#{bin}/dvdnavtex --help")
    assert_equal "dvdnavtex #{version}", shell_output("#{bin}/dvdnavtex --version").strip unless version.head?
    mkdir "empty" do
      assert_match "Cannot read DVD title table", shell_output("#{bin}/dvdnavtex . 2>&1", 1)
      assert_empty Dir["*.vob"]
    end
  end
end
