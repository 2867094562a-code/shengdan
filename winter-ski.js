/* global THREE */
(() => {
  'use strict';

  function makeMountain(length, height, width, villageBaseAt) {
    const pi = Math.PI;
    const chunks = 9;
    const snow = new THREE.Color(0xe0ebf4), shade = new THREE.Color(0x819eb6), stone = new THREE.Color(0x4b6075);
    const ice = new THREE.Color(0xa7d5f0), fresh = new THREE.Color(0xf0f4f8), groom = new THREE.Color(0xcfe0ed);
    const villageSnow = new THREE.Color(0xdce8f8);
    const terrainMaterial = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.93 });
    const tint = new THREE.Color();
    const mountain = new THREE.Group(), skiStrip = new THREE.Group(), plants = new THREE.Group();
    mountain.name = 'Segmented Alpine terrain';
    skiStrip.name = 'Groomed slalom trail sections';
    mountain.visible = false;

    function trail(rawT, sideways = 0) {
      const t = THREE.MathUtils.clamp(rawT, 0, 1);
      const eased = 1 - t * t * (3 - 2 * t);
      const foreAft = Math.sin(pi * t);
      const center = (Math.sin(t * pi * 6) * 31 + Math.sin(t * pi * 11) * 12) * foreAft;
      const crest = (Math.sin(t * pi * 8) * 3.3 + Math.cos(t * pi * 15) * 1.8) * foreAft;
      const ground = height * (eased * 0.51 + (1 - t) * 0.49) + crest;
      return { x: -length * (1 - rawT), y: ground, z: center + sideways, center };
    }

    function widthAt(t) {
      const neck = (at, span) => Math.exp(-Math.pow((t - at) / span, 4));
      return width - neck(0.36, 0.085) * 3.6 - neck(0.58, 0.093) * 3.05;
    }

    function mountainHalfWidth(t) {
      const distance = Math.max(0, (1 - t) * length);
      const widening = THREE.MathUtils.smoothstep(distance, 12, 54);
      const broad = 64 + Math.sin(Math.max(0, Math.min(1, t)) * pi) * 34;
      return THREE.MathUtils.lerp(width * 0.61, broad, widening);
    }

    function ridgeHeight(t, u, course) {
      const off = Math.abs(u);
      const fade = THREE.MathUtils.smoothstep(off, 0.11, 0.94);
      const ridge = Math.sin(t * 34.2 + u * 8.7) * 8 + Math.sin(t * 65 - u * 11.5) * 4.2
        + Math.cos(t * 23.3 + u * 4.9) * 17;
      const shoulders = Math.max(0, Math.sin((off - 0.13) * 4.8)) * 0.68;
      const dome = Math.max(0, Math.cos((t - 0.26) * 2.45));
      const foothill = shoulders * dome * (53 + ridge);
      const edgeFade = 1 - THREE.MathUtils.smoothstep(off, 0.77, 1);
      const endFade = 1 - THREE.MathUtils.smoothstep(t, 0.82, 1.02);
      return Math.max(-0.24, (course.y * (1 - fade) + foothill * endFade) * edgeFade - 0.18 * fade);
    }

    function makeSurface(from, to, rows, cols, paved, village = false) {
      const positions = [], colors = [], indices = [];
      for (let row = 0; row <= rows; row++) {
        const t = THREE.MathUtils.lerp(from, to, row / rows);
        const pt = trail(t);
        const half = paved ? widthAt(t) * 0.58 : mountainHalfWidth(t);
        for (let col = 0; col <= cols; col++) {
          const u = col / cols * 2 - 1;
          let y;
          if (paved) {
            const iceSection = (t > 0.24 && t < 0.43) || (t > 0.51 && t < 0.65);
            const furrow = 0.046 * Math.sin(t * pi * 110 + u * 8);
            y = pt.y + 0.29 + Math.pow(Math.abs(u), 7) * 0.36;
            tint.copy(groom).lerp(iceSection ? ice : fresh, Math.abs(u) * 0.65 + furrow);
            if (iceSection && Math.abs(u) < 0.86) tint.lerp(ice, 0.36);
          } else {
            const raw = ridgeHeight(t, u, pt);
            const wobble = Math.sin(t * 189 + u * 47) * 0.41 + Math.sin(t * 133 - u * 19) * 0.32;
            y = raw + wobble * THREE.MathUtils.smoothstep(Math.abs(u), 0.13, 0.62);
            const grain = Math.sin(t * 63 + u * 32) * 0.51 + Math.sin(t * 87 - u * 16) * 0.49;
            tint.copy(snow).lerp(shade, Math.min(0.73, 0.15 + Math.abs(u) * 0.48 + Math.max(0, grain) * 0.16));
            if (Math.abs(u) > 0.31 && Math.abs(u) < 0.71 && raw > 25 && grain > 0.26) {
              tint.lerp(stone, Math.min(0.83, (grain - 0.26) * 1.68));
            }
          }
          const z = pt.z + u * half;
          if (village) {
            const base = villageBaseAt(pt.x, z);
            const foot = THREE.MathUtils.smoothstep(t, paved ? 0.956 : 0.907, paved ? 1 : 1.010);
            const skirt = THREE.MathUtils.smoothstep(Math.abs(u), paved ? 0.83 : 0.69, 1);
            const blend = Math.max(foot, paved ? skirt * foot : skirt * THREE.MathUtils.smoothstep(t, 0.82, 0.94));
            y = THREE.MathUtils.lerp(y, base - 0.14, blend);
            tint.lerp(villageSnow, blend * 0.79);
          }
          positions.push(pt.x, y, z);
          colors.push(tint.r, tint.g, tint.b);
          if (row && col) {
            const a = (row - 1) * (cols + 1) + col - 1;
            const b = a + cols + 1;
            indices.push(a, a + 1, b, a + 1, b + 1, b);
          }
        }
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
      geo.setIndex(indices);
      geo.computeVertexNormals();
      geo.computeBoundingSphere();
      return new THREE.Mesh(geo, terrainMaterial);
    }

    const previewMountain = makeSurface(-0.042, 1.019, 120, 26, false, true);
    previewMountain.name = 'Village view of Alpine mountain';
    const previewStrip = makeSurface(0, 1, 220, 6, true, true);
    skiStrip.add(previewStrip);
    function sampleSurface(mesh, x, z, from, to, rows, cols) {
      const t = x / length + 1;
      if (t < from || t > to) return -Infinity;
      const rowAt = (t - from) / (to - from) * rows;
      const row = Math.min(rows - 1, Math.floor(rowAt));
      const f = rowAt - row;
      const points = mesh.geometry.attributes.position.array;
      const a = row * (cols + 1) * 3;
      const b = a + (cols + 1) * 3;
      const mix = THREE.MathUtils.lerp;
      const left = mix(points[a + 2], points[b + 2], f);
      const right = mix(points[a + cols * 3 + 2], points[b + cols * 3 + 2], f);
      if (z < left || z > right) return -Infinity;
      const col = Math.min(cols - 1, Math.floor((z - left) / (right - left) * cols)) * 3;
      const loA = a + col, loB = b + col, hiA = loA + 3, hiB = loB + 3;
      const diagonalZ = mix(points[hiA + 2], points[loB + 2], f);
      const diagonalY = mix(points[hiA + 1], points[loB + 1], f);
      if (z <= diagonalZ && f < 1) {
        const edge = mix(points[loA + 2], points[loB + 2], f);
        return mix(mix(points[loA + 1], points[loB + 1], f), diagonalY, (z - edge) / (diagonalZ - edge));
      }
      if (f === 0) return diagonalY;
      const edge = mix(points[hiA + 2], points[hiB + 2], f);
      return mix(diagonalY, mix(points[hiA + 1], points[hiB + 1], f), (z - diagonalZ) / (edge - diagonalZ));
    }
    function villageSurface(x, z) {
      return Math.max(sampleSurface(previewMountain, x, z, -0.042, 1.019, 120, 26),
        sampleSurface(previewStrip, x, z, 0, 1, 220, 6));
    }

    const firGeo = new THREE.ConeGeometry(1, 2.4, 7);
    const snowGeo = new THREE.ConeGeometry(0.78, 0.94, 7);
    const trunkGeo = new THREE.CylinderGeometry(0.095, 0.14, 1, 5);
    const firMat = new THREE.MeshStandardMaterial({ color: 0x235247 });
    const snowMat = new THREE.MeshStandardMaterial({ color: 0xbad4dd });
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x58463c });
    const matrix = new THREE.Object3D();
    const sections = [];
    function stamp(target, idx, x, y, z, size, turn = 0) {
      matrix.position.set(x, y, z);
      matrix.rotation.y = turn;
      matrix.scale.setScalar(size);
      matrix.updateMatrix();
      target.setMatrixAt(idx, matrix.matrix);
    }

    function makeForest(trees, heightAt) {
      const fir = new THREE.InstancedMesh(firGeo, firMat, trees.length * 2);
      const frosted = new THREE.InstancedMesh(snowGeo, snowMat, trees.length * 2);
      const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, trees.length);
      let count = 0;
      for (const { x, z, size, turn } of trees) {
        const base = heightAt(x, z);
        if (!Number.isFinite(base)) continue;
        stamp(trunks, count, x, base + size * 0.47, z, size);
        for (let tier = 0; tier < 2; tier++) {
          const y = base + size * (1.62 + tier * 0.83);
          const s = size * (1 - tier * 0.24);
          stamp(fir, count * 2 + tier, x, y, z, s, turn);
          stamp(frosted, count * 2 + tier, x, y + s * 0.48, z, s, turn);
        }
        count++;
      }
      const forest = new THREE.Group();
      if (count) {
        fir.count = frosted.count = count * 2;
        trunks.count = count;
        forest.add(trunks, fir, frosted);
      }
      plants.add(forest);
      return forest;
    }

    for (let section = 0; section < chunks; section++) {
      const start = section / chunks, end = (section + 1) / chunks;
      const meshStart = section === 0 ? -0.042 : start;
      const meshEnd = section === chunks - 1 ? 1.019 : end;
      const terrain = makeSurface(meshStart, meshEnd, 38, 48, false);
      const distant = makeSurface(meshStart, meshEnd, 15, 21, false);
      const strip = makeSurface(start, end, 45, 8, true);
      mountain.add(terrain, distant);
      skiStrip.add(strip);
      const count = section === 0 ? 0 : section === chunks - 1 ? 17 : 26;
      const trees = [];
      for (let i = 0; i < count; i++) {
        const t = THREE.MathUtils.lerp(start, Math.min(end, 0.936), (i + 0.5) / count);
        const side = i % 2 ? -1 : 1;
        const phase = i + section * 27.92;
        const half = mountainHalfWidth(t);
        const offset = side * Math.min(half * 0.80, widthAt(t) * 0.76 + (0.5 + Math.sin(phase * 7.79) * 0.5) * 25);
        const p = trail(t, offset);
        const size = 0.73 + (0.5 + Math.sin(phase * 5.31) * 0.5) * 1.07;
        trees.push({ x: p.x, z: p.z, size, turn: i * 0.17 });
      }
      const forest = makeForest(trees, (x, z) => sampleSurface(terrain, x, z, meshStart, meshEnd, 38, 48));
      const farForest = makeForest(trees, (x, z) => sampleSurface(distant, x, z, meshStart, meshEnd, 15, 21));
      const previewForest = section >= chunks - 2 ? makeForest(trees, (x, z) => {
        const base = villageSurface(x, z);
        return base > villageBaseAt(x, z) + 0.14 ? base : -Infinity;
      }) : null;
      sections.push({ terrain, distant, strip, forest, farForest, previewForest });
    }

    let activeChunk = null;
    function setCourseView(fraction) {
      const current = fraction === null ? null : Math.min(chunks - 1, Math.floor(fraction * chunks));
      if (current === activeChunk && current !== null) return;
      activeChunk = current;
      previewStrip.visible = current === null;
      sections.forEach(({ terrain, distant, strip, forest, farForest, previewForest }, i) => {
        const relative = current === null ? -Infinity : i - current;
        terrain.visible = relative >= -1 && relative <= 1;
        distant.visible = relative >= 2 && relative <= 5;
        strip.visible = relative >= -1 && relative <= 5;
        forest.visible = terrain.visible;
        farForest.visible = relative >= 2 && relative <= 3;
        if (previewForest) previewForest.visible = current === null;
      });
    }
    setCourseView(null);
    return { mountain, previewMountain, skiStrip, plants, trail, widthAt, setCourseView, villageSurface };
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
    const valleyFloor = new THREE.Mesh(new THREE.PlaneGeometry(1560, 850), new THREE.MeshStandardMaterial({
      color: 0xb8cbd9, roughness: 0.96
    }));
    valleyFloor.position.set(-465, baseY - 0.42, 0);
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
