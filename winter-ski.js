/* global THREE */
(() => {
  'use strict';

  function makeMountain(length, height, width) {
    const pi = Math.PI;
    function trail(rawT, sideways = 0) {
      const t = THREE.MathUtils.clamp(rawT, 0, 1);
      const eased = 1 - t * t * (3 - 2 * t);
      const center = Math.sin(t * pi * 3.0) * 18 * Math.sin(t * pi) + Math.sin(t * pi * 2) * 6;
      const ground = height * (eased * 0.60 + (1 - t) * 0.40) + 2.2 * Math.sin(t * pi * 7.0) * Math.sin(t * pi);
      return { x: -length * (1 - rawT), y: ground, z: center + sideways, center };
    }
    function mountainHalfWidth(t) {
      const distanceFromVillage = Math.max(0, (1 - t) * length);
      const widening = THREE.MathUtils.smoothstep(distanceFromVillage, 12, 54);
      const broad = 64 + Math.sin(Math.max(0, Math.min(1, t)) * pi) * 34;
      return THREE.MathUtils.lerp(width * 0.61, broad, widening);
    }

    function ridgeHeight(t, u, course) {
      const off = Math.abs(u);
      const fade = THREE.MathUtils.smoothstep(off, 0.105, 0.94);
      const ridge = Math.sin(t * 16.2 + u * 8.7) * 8 + Math.sin(t * 34 - u * 11.5) * 4.2
        + Math.cos(t * 7.3 + u * 4.9) * 10;
      const shoulders = Math.max(0, Math.sin((off - 0.13) * 4.8)) * 0.68;
      const dome = Math.max(0, Math.cos((t - 0.26) * 2.45));
      const foothill = shoulders * dome * (28 + ridge);
      const edgeFade = 1 - THREE.MathUtils.smoothstep(off, 0.77, 1);
      const endFade = 1 - THREE.MathUtils.smoothstep(t, 0.82, 1.02);
      return Math.max(-0.24, (course.y * (1 - fade) + foothill * endFade) * edgeFade - 0.18 * fade);
    }

    const terrainCols = 54, terrainRows = 96;
    const terrainPositions = [], terrainColors = [], terrainFaces = [];
    const tint = new THREE.Color();
    const snow = new THREE.Color(0xe0ebf4), shade = new THREE.Color(0x819eb6), stone = new THREE.Color(0x4b6075);
    for (let row = 0; row <= terrainRows; row++) {
      const t = -0.105 + row / terrainRows * 1.134;
      const center = trail(t);
      const flank = mountainHalfWidth(t);
      for (let col = 0; col <= terrainCols; col++) {
        const u = col / terrainCols * 2 - 1;
        const wobble = Math.sin(t * 106 + u * 47) * 0.34 + Math.sin(t * 64 - u * 19) * 0.28;
        const rawHeight = ridgeHeight(t, u, center);
        const y = rawHeight + wobble * THREE.MathUtils.smoothstep(Math.abs(u), 0.13, 0.62);
        terrainPositions.push(center.x, y, center.z + u * flank);
        const texture = Math.sin(t * 31 + u * 32) * 0.50 + Math.sin(t * 57 - u * 16) * 0.50;
        tint.copy(snow).lerp(shade, Math.min(0.73, 0.15 + Math.abs(u) * 0.48 + Math.max(0, texture) * 0.16));
        if (Math.abs(u) > 0.31 && Math.abs(u) < 0.65 && rawHeight > 18 && texture > 0.34) {
          tint.lerp(stone, Math.min(0.72, (texture - 0.34) * 1.75));
        }
        terrainColors.push(tint.r, tint.g, tint.b);
        if (row && col) {
          const a = (row - 1) * (terrainCols + 1) + col - 1;
          const b = a + terrainCols + 1;
          terrainFaces.push(a, a + 1, b, a + 1, b + 1, b);
        }
      }
    }
    function surface(positions, indices, colors) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
      geo.setIndex(indices);
      geo.computeVertexNormals();
      return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
        vertexColors: true, roughness: 0.93, metalness: 0, flatShading: false
      }));
    }
    const mountain = surface(terrainPositions, terrainFaces, terrainColors);
    mountain.name = 'Sculpted Alpine snow terrain';
    const previewPositions = [], previewColors = [], previewFaces = [];
    for (let row = 0; row <= terrainRows; row += 2) {
      for (let col = 0; col <= terrainCols; col += 2) {
        const at = 3 * (row * (terrainCols + 1) + col);
        previewPositions.push(terrainPositions[at], terrainPositions[at + 1], terrainPositions[at + 2]);
        previewColors.push(terrainColors[at], terrainColors[at + 1], terrainColors[at + 2]);
        if (row && col) {
          const prev = (row / 2 - 1) * (terrainCols / 2 + 1) + col / 2 - 1;
          const next = prev + terrainCols / 2 + 1;
          previewFaces.push(prev, prev + 1, next, prev + 1, next + 1, next);
        }
      }
    }
    const previewMountain = surface(previewPositions, previewFaces, previewColors);
    previewMountain.name = 'Village view of the Alpine mountain';
    mountain.visible = false;
    const routePositions = [], routeColors = [], routeFaces = [];
    const sections = 132, lanes = 8;
    const ice = new THREE.Color(0xb0daf0), fresh = new THREE.Color(0xf0f4f8), groom = new THREE.Color(0xcfe0ed);
    for (let row = 0; row <= sections; row++) {
      const t = row / sections;
      for (let col = 0; col <= lanes; col++) {
        const u = col / lanes * 2 - 1;
        const pt = trail(t, u * width * 0.59);
        routePositions.push(pt.x, pt.y + 0.29 + Math.pow(Math.abs(u), 7) * 0.36, pt.z);
        tint.copy(groom).lerp(t > 0.36 && t < 0.66 ? ice : fresh, Math.abs(u) * 0.67 + 0.04 * Math.sin(t * pi * 32));
        routeColors.push(tint.r, tint.g, tint.b);
        if (row && col) {
          const a = (row - 1) * (lanes + 1) + col - 1;
          const b = a + lanes + 1;
          routeFaces.push(a, a + 1, b, a + 1, b + 1, b);
        }
      }
    }
    const skiStrip = surface(routePositions, routeFaces, routeColors);
    skiStrip.name = 'Groomed slalom trail';

    const plants = new THREE.Group();
    const treeCounts = 102;
    const evergreen = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 2.4, 7), new THREE.MeshStandardMaterial({ color: 0x235247 }), treeCounts * 2);
    const frosted = new THREE.InstancedMesh(new THREE.ConeGeometry(0.78, 0.94, 7), new THREE.MeshStandardMaterial({ color: 0xbad4dd }), treeCounts * 2);
    const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.095, 0.14, 1, 5), new THREE.MeshStandardMaterial({ color: 0x58463c }), treeCounts);
    const marker = new THREE.Object3D();
    function place(instances, i, x, y, z, size, turn = 0) {
      marker.position.set(x, y, z);
      marker.rotation.y = turn;
      marker.scale.setScalar(size);
      marker.updateMatrix();
      instances.setMatrixAt(i, marker.matrix);
    }
    for (let i = 0; i < treeCounts; i++) {
      const t = 0.15 + (i + 0.5) / treeCounts * 0.72;
      const sign = i % 2 ? -1 : 1;
      const half = mountainHalfWidth(t);
      const offset = sign * Math.min(half * 0.81, width * 0.79 + (0.5 + Math.sin(i * 7.79) * 0.5) * 23);
      const p = trail(t, offset);
      const base = ridgeHeight(t, offset / half, p);
      const size = 0.70 + (0.5 + Math.sin(i * 5.31) * 0.5) * 1.0;
      place(trunk, i, p.x, base + size * 0.47, p.z, size);
      for (let tier = 0; tier < 2; tier++) {
        const y = base + size * (1.62 + tier * 0.83);
        const layerSize = size * (1 - tier * 0.24);
        place(evergreen, i * 2 + tier, p.x, y, p.z, layerSize, i * 0.17);
        place(frosted, i * 2 + tier, p.x, y + layerSize * 0.48, p.z, layerSize, i * 0.17);
      }
    }
    // The instanced forests span the entire run, so a single-origin bound would cull them incorrectly in r128.
    for (const trees of [evergreen, frosted, trunk]) trees.frustumCulled = false;
    plants.add(evergreen, frosted, trunk);
    return { mountain, previewMountain, skiStrip, plants, trail };
  }

  function makeJumpRamp(trail, at, length, width, material) {
    const middle = trail(at);
    const halfLength = length * 0.5, halfWidth = width * 0.5;
    const slope = (trail(at + 0.003).y - trail(at - 0.003).y) /
      (trail(at + 0.003).x - trail(at - 0.003).x);
    const x0 = middle.x - halfLength, x1 = middle.x + halfLength;
    const z0 = middle.z - halfWidth, z1 = middle.z + halfWidth;
    const y0 = middle.y - halfLength * slope + 0.33;
    const y1 = y0 + 0.77;
    const bottom = middle.y + Math.min(0, halfLength * slope) - 0.11;
    const bounds = new THREE.Box3(new THREE.Vector3(x0, bottom, z0), new THREE.Vector3(x1, y1, z1));
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute([
      x0, bottom, z0, x0, bottom, z1, x1, bottom, z0, x1, bottom, z1,
      x0, y0, z0, x0, y0, z1, x1, y1, z0, x1, y1, z1
    ], 3));
    geometry.setIndex([
      4, 5, 6, 5, 7, 6,
      0, 2, 1, 1, 2, 3,
      0, 4, 2, 4, 6, 2,
      1, 3, 5, 5, 3, 7,
      0, 1, 4, 1, 5, 4,
      2, 6, 3, 3, 6, 7
    ]);
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry, material);
    mesh.name = 'Ski jump ramp and collision surface';
    return {
      at, mesh, bounds, top: x => THREE.MathUtils.lerp(y0, y1, THREE.MathUtils.clamp((x - x0) / length, 0, 1))
    };
  }

  function alpineScene(THREE, glowTex, baseY) {
    const world = new THREE.Scene();
    world.background = new THREE.Color(0x101f39);
    world.fog = new THREE.FogExp2(0x1c304e, 0.0062);
    world.add(new THREE.HemisphereLight(0xafd4ff, 0x637094, 0.94));
    const moon = new THREE.DirectionalLight(0xffe4c3, 1.12);
    moon.position.set(42, 68, 25);
    world.add(moon);
    const valleyFloor = new THREE.Mesh(new THREE.PlaneGeometry(900, 700), new THREE.MeshStandardMaterial({
      color: 0xb8cbd9, roughness: 0.96
    }));
    valleyFloor.position.set(-210, baseY - 0.42, 0);
    valleyFloor.rotation.x = -Math.PI / 2;
    world.add(valleyFloor);
    for (const [layer, depth, hue] of [[0, 23, 0x748ca9], [1, 107, 0x64809e]]) {
      const vertices = [], faces = [];
      for (let i = 0; i <= 48; i++) {
        const t = i / 48, z = -255 + t * 510;
        const peak = Math.max(7, 29 + 15 * Math.sin(t * 18 + layer * 6) + 11 * Math.sin(t * 43 + layer * 2)
          + 7 * Math.cos(t * 66 + layer * 4));
        const x = depth + 16 * Math.sin(t * 11.8 + layer);
        vertices.push(x - 28, baseY - 0.45, z, x, baseY + peak, z, x + 22, baseY - 0.45, z);
        if (i) {
          const k = (i - 1) * 3;
          faces.push(k, k + 3, k + 1, k + 1, k + 3, k + 4, k + 1, k + 4, k + 2, k + 2, k + 4, k + 5);
        }
      }
      const ridge = new THREE.BufferGeometry();
      ridge.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
      ridge.setIndex(faces);
      ridge.computeVertexNormals();
      world.add(new THREE.Mesh(ridge, new THREE.MeshStandardMaterial({
        color: hue, roughness: 1, flatShading: true, side: THREE.DoubleSide
      })));
    }

    const sky = new THREE.Mesh(new THREE.SphereGeometry(520, 24, 14), new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      vertexShader: 'varying vec3 direction; void main(){direction=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `
        varying vec3 direction;
        uniform float now;
        void main() {
          vec3 d=normalize(direction);
          float h=smoothstep(-.18,.72,d.y);
          vec3 color=mix(vec3(.13,.23,.37),vec3(.015,.033,.087),h);
          float angle=atan(d.z,d.x);
          float ribbon=.30+.070*sin(angle*3.+now*.27)+.041*sin(angle*8.-now*.31);
          float a=exp(-abs(d.y-ribbon)*28.)*smoothstep(-.65,.52,sin(angle*1.6+.66));
          color+=a*mix(vec3(.035,.37,.29),vec3(.20,.20,.44),.5+.5*sin(angle*4.));
          gl_FragColor=vec4(color,1.);
        }`,
      uniforms: { now: { value: 0 } }
    }));
    sky.renderOrder = -10;
    world.add(sky);
    const points = new Float32Array(382 * 3);
    for (let i = 0; i < 382; i++) {
      const az = ((i * 0.6180339887) % 1) * Math.PI * 2;
      const el = 0.28 + ((i * 0.41421356) % 1) * 1.21;
      points[3 * i] = Math.cos(az) * Math.cos(el) * 277;
      points[3 * i + 1] = Math.sin(el) * 277;
      points[3 * i + 2] = Math.sin(az) * Math.cos(el) * 277;
    }
    const starGeo = new THREE.BufferGeometry();
    starGeo.setAttribute('position', new THREE.BufferAttribute(points, 3));
    const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({
      size: 0.72, map: glowTex, color: 0xd2ebff, transparent: true, opacity: 0.69, fog: false, depthWrite: false
    }));
    world.add(stars);
    return { world, sky, stars };
  }

  function makeSkiEffects(world, glowTexture) {
    const capacity = 96, buffer = new Float32Array(capacity * 3);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(buffer, 3).setUsage(THREE.DynamicDrawUsage));
    geometry.setDrawRange(0, 0);
    const snow = new THREE.Points(geometry, new THREE.PointsMaterial({
      color: 0xdaf6ff, map: glowTexture, size: 0.32, transparent: true, opacity: 0.84,
      depthWrite: false, blending: THREE.AdditiveBlending
    }));
    snow.frustumCulled = false;
    world.add(snow);
    const particles = Array.from({ length: capacity }, () => ({ x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, life: 0 }));
    let slot = 0;
    function burst(x, y, z, count, energy) {
      for (let i = 0; i < count; i++) {
        const p = particles[slot];
        slot = (slot + 1) % capacity;
        const sign = i % 2 ? -1 : 1;
        Object.assign(p, {
          x: x - 0.22, y: y + 0.08, z: z + sign * 0.17,
          vx: -(1 + Math.random() * 2.4) * energy,
          vy: (0.6 + Math.random() * 2.8) * energy,
          vz: sign * (0.9 + Math.random() * 2.1) * energy, life: 0.27 + Math.random() * 0.56
        });
      }
    }
    function update(dt) {
      let visible = 0;
      for (const p of particles) {
        if (p.life <= 0) continue;
        p.life -= dt;
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
        p.vy -= dt * 3.5;
        buffer[visible++] = p.x;
        buffer[visible++] = p.y;
        buffer[visible++] = p.z;
      }
      geometry.setDrawRange(0, visible / 3);
      geometry.attributes.position.needsUpdate = true;
    }
    function clear() {
      particles.forEach((p) => { p.life = 0; });
      geometry.setDrawRange(0, 0);
    }
    return { burst, update, clear };
  }

  Object.assign(window.SnowVillageFestival, { makeMountain, makeJumpRamp, alpineScene, makeSkiEffects });
})();
