# syft, official static release binary. Bump: version, then the four hashes
# (`nix store prefetch-file <url>`). Keep in sync with IMAGE in scripts/sbom.py.
{ pkgs, ... }:
let
  system = pkgs.stdenv.hostPlatform.system;
  target = {
    x86_64-linux = "linux_amd64";
    aarch64-linux = "linux_arm64";
    x86_64-darwin = "darwin_amd64";
    aarch64-darwin = "darwin_arm64";
  }.${system};
  hash = {
    x86_64-linux = "sha256-i/axufHNC56spZX49LRfXSgVhQpbD3jTH6wAI3ctJOg=";
    aarch64-linux = "sha256-PZxE985YWZ072BRh3+wdt50N9VkEhTdoMbB5iWRIseI=";
    x86_64-darwin = "sha256-LJqbccxEN+PPMqTx/wWGfLSvyKj3+pPuHcTc1t5jLMQ=";
    aarch64-darwin = "sha256-JIGL4xyUc615HoCAJBLglC2oonR/rLU0MrDDBTppkFM=";
  }.${system};
in
pkgs.stdenvNoCC.mkDerivation rec {
  pname = "syft";
  version = "1.58.0";
  src = pkgs.fetchurl {
    url = "https://github.com/anchore/syft/releases/download/v${version}/syft_${version}_${target}.tar.gz";
    inherit hash;
  };
  sourceRoot = ".";
  installPhase = "install -Dm755 syft $out/bin/syft";
}
