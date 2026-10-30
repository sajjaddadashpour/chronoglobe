# Data repair
Run after refreshing snapshots: `cd tools/geofix && npm i && node scan.mjs fix && node fixam.cjs`.
scan.mjs rewinds polygons whose spherical area (d3.geoArea) exceeds 2*pi (inverted winding renders as a whole-globe patch). fixam.cjs drops unnamed polygons whose rings jump across the antimeridian.
