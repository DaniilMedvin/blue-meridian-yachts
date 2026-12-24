#!/bin/bash
# Собирает яхту в Blender (flatpak), запекает тени и сжимает GLB для сайта
set -e
cd "$(dirname "$(readlink -f "$0")")"
flatpak run org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$PWD/yacht.py"
flatpak run org.blender.Blender -b "$PWD/yacht.blend" --python-exit-code 1 -P "$PWD/export.py"
npx -y @gltf-transform/cli@4 meshopt yacht.glb ../public/model/yacht.glb
