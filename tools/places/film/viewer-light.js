// Shows a model lit by film_light.py in three.js. Give it the library, the loaded model.glb scene, film.json and a loader for pictures.
// "film" groups are finished colour, drawn as they are. "light" groups are the model's own surface times the stored light.
// Both use MeshBasicMaterial, so lamps in the scene never touch them: add a sun lamp and it lights only moving things.

export async function applyLight(THREE, scene, film, light, load, { size = 'full', surface = null } = {}) {
  const jobs = [];
  for (const [name, g] of Object.entries(film.groups)) {
    const root = scene.getObjectByName(name);
    if (!root) throw new Error('film.json names a group that the model lacks: ' + name);
    jobs.push(load(`${size}/${light}-${name}.webp`).then(t => {
      t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
      root.traverse(o => {
        if (!o.isMesh) return;
        const old = o.userData.own ??= o.material;
        let m;
        if (g.store === 'light') {
          t.channel = o.geometry.attributes.uv1 ? 1 : 0;
          m = surface?.(old.name.replace(/^~/, ''), old) ?? new THREE.MeshBasicMaterial({ color: old.color });
          const own = m.onBeforeCompile;
          m.onBeforeCompile = (s, r) => {       // the picture holds the square root of the light, so that dark rooms keep their detail
            own.call(m, s, r);
            const at = 'vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );';
            s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps);     // for lit materials
            if (!s.fragmentShader.includes(at)) throw new Error('three.js changed how it reads stored light; update viewer-light.js');
            s.fragmentShader = s.fragmentShader.replace(at, at + ' lightMapTexel.rgb *= lightMapTexel.rgb;');
          };
          m.lightMap = t; m.lightMapIntensity = g.top[light] * Math.PI;      // three divides stored light by pi, Blender already has
        } else m = new THREE.MeshBasicMaterial({ map: t, toneMapped: false });
        if (o.material !== old) o.material.dispose();
        o.material = m;
      });
      return t;
    }));
  }
  return Promise.all(jobs);      // keep these, and dispose of them before the next light is loaded
}

// Lamps for people, animals and other moving things. lit(point) is a yes or no: does the sun reach that spot?
export function lampsFor(THREE, film, light) {
  const q = film.lights[light];
  const sun = new THREE.DirectionalLight(new THREE.Color(...q.colour), q.sun);
  sun.position.set(...q.toSun).multiplyScalar(100);
  const sky = new THREE.HemisphereLight(0x9db4d6, 0x8a7458, q.sky * 1.5);     // by eye, not measured
  const ray = new THREE.Raycaster(), way = new THREE.Vector3(...q.toSun);
  return { sun, sky, lit: (p, walls) => { ray.set(p, way); return ray.intersectObject(walls, true).length === 0; } };
}
