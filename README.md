# ZZMI Mesh Analyzer Pro

Blender add-on for inspecting and comparing meshes used in ZZMI/XXMI modding workflows.

## Main features

- Export local and world-space vertex coordinates
- Export selected vertices and selection bounds
- Export spatial bands along X, Y, or Z
- Export boundary vertices
- Export vertex groups and bone weights
- Measure nearest-point distances between meshes
- Export deformation deltas against a reference mesh
- Produce JSON and CSV logs suitable for scripted analysis

## Typical workflow

1. Import or open the Blender project containing Body, Feet, Boots, Jacket, or accessory meshes.
2. Select one or more mesh objects.
3. Open `3D View > N Panel > ZZMI Pro`.
4. Choose an output directory.
5. Set:
   - **Contact Target** for distance/contact analysis.
   - **Reference Mesh** for original-versus-modified delta analysis.
6. Click **Export Pro Analysis**.
7. Share the generated analysis folder when troubleshooting clipping, gaps, or fit issues.

## Installation

1. Download or package the `zzmi_mesh_analyzer_pro` folder as a ZIP.
2. In Blender, open `Edit > Preferences > Add-ons`.
3. Click `Install from Disk`.
4. Select the ZIP and enable **ZZMI Mesh Analyzer Pro**.

## Compatibility

- Blender 3.6+
- Tested conceptually for Blender 5.x API-compatible operations
- Uses only Blender's Python API and standard library

## Privacy

The add-on works locally. It does not upload or transmit files.
