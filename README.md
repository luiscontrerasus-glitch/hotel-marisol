# Hotel Marisol

**Experimental prototype (December 2026).** This is an AI-assisted graphics experiment. Luis directed the concept and visual revisions; Astra generated implementation code and art-generation scripts. Existing third-party asset and engine credits are preserved below. The repository contains the browser source and art-generation scripts. A release archive containing the full runnable distribution, textures and editable Blender scene is prepared; the repository alone does not include those large assets. The full archive is required to follow the launch instructions below.

A first-person walk through a tropical hotel during a storm. The lobby, terrace and architectural details were built for this project. The explored space measures about 18 by 20 metres. The hosted experience runs entirely in the browser. There are no analytics, account hooks, network services or runtime asset CDNs in the application.

## Walk

WASD moves. Click once for mouse capture and press Escape to release. Drag to look if pointer lock is unavailable. The arrow keys look around. Hold C to lower your eye level or Shift to walk faster. On touch, drag on the left to walk and on the right to look. The first gesture starts the synthesized soundscape. The camera moves slightly with each footfall, settling when stopped. The reduced motion preference disables this effect. Use a modern desktop browser with hardware acceleration for the best results.

## Launch the included build

Extract the archive, open a terminal in the extracted project and serve the dist directory over HTTP.

```sh
python -m http.server 8080 --directory dist
```

Open [the local experience](http://localhost:8080/). A loopback address or HTTPS is needed for WebGPU. Three.js starts its WebGL 2 backend when the browser cannot initialize WebGPU. Large geometry buffers and planar reflections make software rendering slow.

## Edit the browser experience

Use Node.js 22 or later with npm. The ready-to-run build and all its assets are included.

```sh
npm ci
npm test
npm run build
```

- `src/main.js` sets the camera, renderer, environmental lighting and resolution budget.
- `src/optics.js` renders a linear HDR image. The camera adapts to the direction of view and the transition between the room and terrace. The pass models highlight diffusion, lens distortion, a slight separation of wavelengths and film grain.
- `src/load.js` reads the geometry stream, which stores per-material arrays of signed positions, normals, UVs, irradiance and delta-coded triangle indices. `src/partition.js` shares the buffers between spatial groups to cull geometry outside each camera frustum.
- `src/surfaces.js` contains the Three.js Shading Language materials. A planar camera renders the scene again for wet tile reflections. Rough areas sample softer mip levels. A unique moisture map places water near the terrace and a leak. Rain impacts disturb reflected detail and the Fresnel term increases reflectivity at grazing angles. A second mask places dirt and fissures around obstacles and walkways.
- `src/coast.js` builds the sky, distant headlands, crossing wave trains, foam, wind-driven rain and small clusters of ballistic splash droplets. `src/detail.js` supplies coastal outcrops, light diffusion and cut glass edges.
- `src/keys.js` contains the movement, pointer, touch and collision code. `src/storm.js` creates the stereo rain and surf from filtered noise.
- `check.mjs` verifies all triangle indices and texture files and tests walking routes and collision bounds.

For repeatable inspections, append `?view=sea`, `?view=facade`, `?view=desk`, `?view=lounge`, `?view=doors`, `?view=hall`, `?view=plants` or `?view=floor` to the page address. The camera remains freely movable.

## Blender and offline generation

The downloadable archive includes **Hotel-Marisol.blend** with the editable mesh groups, packed reference textures, lights and entrance camera. Open it with Blender 4.3 or later. The scene is organized by surface material. The browser adds the water, cloud lighting, floor inlays, live reflections, weather and wind. Blender material previews are an approximation of the browser shaders.

The source of the geometry is `art/hotel.py`, which also runs `art/details.py` for the ledger, keys, room tags, service pieces, plant debris and other small meshes. `art/weather.py` generates marble, the court masks, stains and printed textures. Change this script to regenerate the runtime batches. Saving changes in the Blender master alone does not update the browser geometry. Coordinates are metres with +Z up in Blender and +Y up in Three.js. Change collision shapes in `src/keys.js` when moving substantial objects.

The commands below describe the optional Linux rebuild of the art assets. It uses Blender 4.3.2, Python with Pillow, NumPy and SciPy, curl, Liberation Serif, GCC with OpenMP and the Embree 4 runtime. The downloads need network access. The studio directory holds intermediate files. Run these commands from the project root, then rebuild the browser bundle.

```sh
export STUDIO=/tmp/mat
mkdir -p "$STUDIO" dist/assets
python3 art/fetch.py
python3 art/materials.py
python3 art/weather.py
blender -b -P art/sky.py
blender -b -P art/hotel.py -- --save
blender -b "$STUDIO/Marisol.blend" -P art/finish.py
python3 art/paint.py
g++ -std=c++17 -O3 -ffast-math -fopenmp art/bake.cpp -o "$STUDIO/light" -l:libembree4.so.4
(cd "$STUDIO" && OMP_NUM_THREADS=8 ./light)
python3 art/pack.py
npm test
npm run build
```

## Light transport and limitations

The offline Embree bake samples a nonuniform overcast sky and area lights at mesh vertices. It caches cosine-weighted first hits with barycentric coordinates and reuses those hits for three diffuse interreflection passes. Approximate linear diffuse reflectances come from `art/paint.py`. A second gather casts 96 rays at each floor sample. The resulting 972 × 1080 light map has 54 samples per metre. The floor uses a separate map to preserve small shadows under the furniture, leaves and scattered fragments.

The browser decodes the baked diffuse field, adds live point and directional lights, and uses the sky environment for the specular response of solid surfaces. A second camera reflects the current scene across the floor plane. Diffuse shadows stay fixed as the leaves and linen move. Glass, spray and the distant shoreline are approximate. Performance depends on browser and GPU.

## Credits

Architecture, ornaments, reception desk and cabinets, lamps, palm and vine geometry, terrace, procedural weather, surface effects and movement were authored for this project. The art direction draws on photographs of [The Surf Club in Surfside](https://thesurfclub.com/the-surf-club.php) and the [abandoned hotel at Bedugul in Bali](https://travel.nine.com.au/destinations/bali-abandoned-ghost-hotel-photos/aae5762c-b9c9-4415-b34a-18ee04d7093e).

Textures, sky and selected furnishings and plants are [Poly Haven CC0 assets](https://polyhaven.com/license). The original asset identifiers are listed below. Each asset page is available by appending its identifier to https://polyhaven.com/a/ .

- Props and plants — sofa_03, vintage_suitcase, anthurium_botany_01, calathea_orbifolia_01 and fern_02.
- Sky — kloofendal_overcast_puresky.
- Surface scans — marble_01, floor_tiles_06, worn_tile_floor, worn_mossy_plasterwall, damaged_plaster, blue_plaster_weathered, black_walnut_veneer_03, palm_bark, grey_plaster_03, rust_coarse_01, concrete_moss, dry_decay_leaves and grey_cartago_01.

Three.js is distributed under the MIT license. See `dist/THREE-LICENSE.txt` and `dist/main.js.LEGAL.txt`.
