#!/usr/bin/env bash
# Downloads the CC0 scene assets the Blender films use (Poly Haven, no
# attribution required) into media-src/assets/. They are git-ignored; run
# this once on a new machine before rendering.
#   bash media-src/fetch-assets.sh
set -euo pipefail
cd "$(dirname "$0")"
DL=https://dl.polyhaven.org/file/ph-assets
get() { # url dest
  mkdir -p "$(dirname "$2")"
  [ -s "$2" ] || curl -fsSL "$1" -o "$2"
}
# Dusk sky with real clouds, no ground baked in.
get "$DL/HDRIs/hdr/4k/kloppenheim_06_puresky_4k.hdr" assets/sky/kloppenheim_06_puresky_4k.hdr
# Scanned rocks (glTF + textures, kept in their published folder layout).
for m in boulder_01 rock_09; do
  get "$DL/Models/gltf/2k/$m/${m}_2k.gltf" "assets/$m/${m}_2k.gltf"
  get "$DL/Models/gltf/2k/$m/$m.bin" "assets/$m/$m.bin"
  for t in diff nor_gl arm; do
    get "$DL/Models/jpg/2k/$m/${m}_${t}_2k.jpg" "assets/$m/textures/${m}_${t}_2k.jpg"
  done
done
# Moss, grass and rock ground.
for t in diff nor_gl rough disp; do
  get "$DL/Textures/jpg/2k/aerial_grass_rock/aerial_grass_rock_${t}_2k.jpg" "assets/aerial_grass_rock/aerial_grass_rock_${t}_2k.jpg"
done
echo "assets ready:"; du -sh assets
