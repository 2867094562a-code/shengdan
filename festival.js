/* global THREE */
(() => {
  'use strict';

  const gold = 0xffd789;
  const candlelight = 0xffebbb;
  const red = 0xbb2944;
  const pine = 0x235943;
  const wood = 0x563628;
  const ice = 0xa7e8ff;

  function decorate(scene, heightAt, places, routes) {
    const batches = new Map();
    const rotation = new THREE.Euler();
    const quaternion = new THREE.Quaternion();
    const position = new THREE.Vector3();
    const scale = new THREE.Vector3();
    const surface = new THREE.MeshStandardMaterial({ roughness: 0.77 });
    const glow = new THREE.MeshBasicMaterial();
    const box = new THREE.BoxGeometry(1, 1, 1);
    const bead = new THREE.IcosahedronGeometry(1);
    const taper = new THREE.CylinderGeometry(0.55, 0.7, 1, 8);
    const ring = new THREE.TorusGeometry(1, 0.17, 6, 20);
    const star = new THREE.OctahedronGeometry(1);
    const snow = new THREE.PlaneGeometry(1, 1);
    const glowCanvas = document.createElement('canvas');
    glowCanvas.width = glowCanvas.height = 64;
    const ctx = glowCanvas.getContext('2d');
    const halo = ctx.createRadialGradient(32, 32, 0, 32, 32, 31);
    halo.addColorStop(0, 'rgba(255,255,255,.42)');
    halo.addColorStop(0.45, 'rgba(255,255,255,.19)');
    halo.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, 64, 64);
    const snowGlow = new THREE.MeshBasicMaterial({
      map: new THREE.CanvasTexture(glowCanvas), transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending, opacity: 0.7
    });

    function stamp(geometry, material, color, x, y, z, sx, sy, sz, yaw = 0, roll = 0, pitch = 0) {
      const key = geometry.id + ':' + material.id;
      if (!batches.has(key)) batches.set(key, { geometry, material, matrices: [], colors: [] });
      const batch = batches.get(key);
      rotation.set(pitch, yaw, roll, 'YXZ');
      quaternion.setFromEuler(rotation);
      position.set(x, y, z);
      scale.set(sx, sy, sz);
      batch.matrices.push(new THREE.Matrix4().compose(position, quaternion, scale));
      batch.colors.push(new THREE.Color(color));
    }

    function lantern(x, y, z, color, size = 1) {
      stamp(taper, surface, wood, x, y + 0.44 * size, z, 0.13 * size, 0.88 * size, 0.13 * size);
      stamp(box, surface, wood, x, y + 0.94 * size, z, 0.26 * size, 0.08 * size, 0.26 * size);
      stamp(box, glow, color, x, y + 1.06 * size, z, 0.15 * size, 0.19 * size, 0.15 * size);
      stamp(taper, surface, gold, x, y + 1.21 * size, z, 0.21 * size, 0.10 * size, 0.21 * size);
      stamp(snow, snowGlow, color, x, y + 0.047, z, 3.7 * size, 3.7 * size, 1, 0, 0, -Math.PI / 2);
    }

    function gift(x, y, z, size, color, yaw = 0) {
      stamp(box, surface, color, x, y + 0.24 * size, z, 0.54 * size, 0.48 * size, 0.5 * size, yaw);
      stamp(box, surface, gold, x, y + 0.246 * size, z, 0.10 * size, 0.49 * size, 0.51 * size, yaw);
      stamp(box, surface, gold, x, y + 0.248 * size, z, 0.55 * size, 0.49 * size, 0.10 * size, yaw);
      for (const side of [-1, 1]) {
        stamp(bead, surface, gold, x + side * 0.09 * size, y + 0.51 * size, z, 0.13 * size, 0.055 * size, 0.055 * size, yaw, side * 0.4);
      }
    }

    const fittings = {
      wreath(w, h, span, color) {
        w(ring, surface, pine, 0, h, 0, span, span, span * 0.47);
        w(ring, surface, wood, 0, h, -0.03, span * 0.9, span * 0.9, span * 0.48);
        for (let i = 0; i < 12; i++) {
          const a = i * Math.PI / 6;
          w(bead, i % 3 ? surface : glow, i % 3 ? red : color, Math.cos(a) * span, h + Math.sin(a) * span, 0.12, 0.11, 0.11, 0.09);
        }
        for (const side of [-1, 1]) w(bead, surface, red, side * span * 0.25, h - span, 0.12, span * 0.34, span * 0.16, span * 0.18, side * 0.37);
      },
      garland(w, h, span, color, dip = 0.4) {
        const count = Math.max(9, Math.ceil(span / 0.24));
        for (let i = 0; i <= count; i++) {
          const t = i / count;
          const x = (t - 0.5) * span;
          const y = h - Math.sin(t * Math.PI) * dip;
          w(bead, surface, i % 3 ? pine : 0x307450, x, y, 0, 0.2, 0.105, 0.105, i % 2 ? 0.32 : -0.32);
          if (i % 2 === 0) w(bead, glow, i % 4 ? color : red, x, y - 0.085, 0.077, 0.052, 0.057, 0.054);
        }
      },
      stars(w, h, span, color) {
        for (let i = -2; i <= 2; i++) {
          const drop = Math.abs(i) * 0.16;
          w(box, surface, gold, i * span / 4, h - 0.45 - drop * 0.5, 0, 0.018, 0.9 + drop, 0.018);
          w(star, glow, i % 2 === 0 ? color : gold, i * span / 4, h - 0.9 - drop, 0, 0.13, 0.26, 0.13);
        }
      },
      arch(w, h, span, color) {
        for (const side of [-1, 1]) {
          w(box, surface, wood, side * span / 2, h / 2, 0, 0.17, h, 0.19);
          w(star, glow, color, side * span / 2, h + 0.13, 0, 0.13, 0.26, 0.13);
        }
        w(box, surface, wood, 0, h, 0, span + 0.18, 0.10, 0.14);
        fittings.garland(w, h, span, color, 0.38);
      },
      ribbons(w, h, span, color) {
        for (const side of [-1, 1]) {
          const x = side * span / 2;
          w(box, surface, wood, x, h / 2, 0, 0.10, h, 0.12);
          w(box, surface, color, x + side * 0.26, h - 0.46, 0, 0.54, 0.85, 0.045);
          w(star, glow, gold, x + side * 0.26, h - 0.37, 0.047, 0.10, 0.20, 0.10);
        }
      },
      candles(w, h, span, color) {
        for (let i = 0; i < 5; i++) {
          const x = (i - 2) * span / 5;
          const size = [0.22, 0.32, 0.38, 0.3, 0.20][i];
          w(taper, surface, i % 2 ? red : 0xf3e9d1, x, h + size / 2, 0, 0.13, size, 0.13);
          w(star, glow, color, x, h + size + 0.075, 0, 0.05, 0.11, 0.05);
        }
      },
      gifts(w, h, span, color) {
        for (let i = -1; i <= 1; i++) {
          const x = i * span / 3;
          const size = i === 0 ? 1.4 : 0.96;
          w(box, surface, [red, color, pine][i + 1], x, h + 0.22 * size, 0, 0.55 * size, 0.44 * size, 0.48 * size, i * 0.12);
          w(box, surface, gold, x, h + 0.22 * size, 0, 0.12 * size, 0.45 * size, 0.49 * size, i * 0.12);
          w(bead, surface, gold, x, h + 0.47 * size, 0, 0.18 * size, 0.07 * size, 0.09 * size);
        }
      }
    };

    for (const place of places) {
      const { x, z, color = candlelight, yaw = 0, fixtures = [], lights = [] } = place;
      const y = heightAt(x, z);
      const cos = Math.cos(yaw), sin = Math.sin(yaw);
      for (const [kind, offsetX, offsetZ, height, width] of fixtures) {
        const world = (geo, mat, hue, dx, dy, dz, sx, sy, sz, roll = 0) => {
          dx += offsetX;
          dz += offsetZ;
          stamp(geo, mat, hue, x + dx * cos + dz * sin, y + dy, z + dz * cos - dx * sin, sx, sy, sz, yaw, roll);
        };
        fittings[kind](world, height, width, color);
      }
      for (const [dx, dz, size] of lights) {
        const lx = x + dx * cos + dz * sin, lz = z + dz * cos - dx * sin;
        lantern(lx, heightAt(lx, lz), lz, color, size);
      }
    }

    for (const { nodes, color } of routes) {
      for (let i = 1; i < nodes.length; i++) {
        const [ax, az] = nodes[i - 1], [bx, bz] = nodes[i];
        const distance = Math.hypot(bx - ax, bz - az);
        const count = Math.floor(distance / 5.2);
        for (let step = 1; step <= count; step++) {
          const t = step / (count + 1);
          const side = (step + i) % 2 ? -1 : 1;
          const x = ax + (bx - ax) * t - (bz - az) / distance * 1.55 * side;
          const z = az + (bz - az) * t + (bx - ax) / distance * 1.55 * side;
          lantern(x, heightAt(x, z), z, color, 0.63);
          if (step === 1 && i % 2) gift(x + 0.37, heightAt(x, z), z + 0.28, 0.63, red, 0.4);
        }
      }
    }

    const lights = new THREE.Group();
    lights.name = 'Christmas village decorations';
    for (const { geometry, material, matrices, colors } of batches.values()) {
      const mesh = new THREE.InstancedMesh(geometry, material, matrices.length);
      matrices.forEach((matrix, i) => {
        mesh.setMatrixAt(i, matrix);
        mesh.setColorAt(i, colors[i]);
      });
      mesh.frustumCulled = false;
      lights.add(mesh);
    }
    scene.add(lights);
    return lights;
  }

  function makeDish(kind, color) {
    const root = new THREE.Group();
    const body = new THREE.MeshStandardMaterial({ color: kind === 'pie' ? 0xcb8741 : 0xf9e6c4, roughness: 0.56 });
    const filling = new THREE.MeshStandardMaterial({ color, roughness: 0.44 });
    const garnish = new THREE.MeshStandardMaterial({ color: kind === 'pie' ? 0xfcd193 : 0x509760, roughness: 0.67 });
    const pieces = [];
    function add(geometry, material, x, y, z) {
      const mesh = new THREE.Mesh(geometry, material);
      mesh.position.set(x, y, z);
      root.add(mesh);
      return mesh;
    }
    let liquid = null;
    if (kind === 'pie') {
      add(new THREE.CylinderGeometry(0.16, 0.12, 0.026, 24), body, 0, 0.023, 0);
      add(new THREE.CylinderGeometry(0.16, 0.15, 0.016, 24), garnish, 0, 0.034, 0);
      for (let i = 0; i < 5; i++) {
        const a = i * Math.PI * 2 / 5;
        const piece = new THREE.Group();
        const fruit = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.122, 0.044, 7, 1, false, a, 1.2), filling);
        fruit.position.y = 0.062;
        const crust = new THREE.Mesh(new THREE.CylinderGeometry(0.158, 0.152, 0.046, 7, 1, true, a, 1.2), body);
        crust.position.y = 0.062;
        const mark = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.014, 0.07), garnish);
        mark.position.set(Math.sin(a + 0.6) * 0.082, 0.087, Math.cos(a + 0.6) * 0.082);
        mark.rotation.y = a + 0.6;
        piece.add(fruit, crust, mark);
        root.add(piece);
        pieces.push(piece);
      }
    } else if (kind === 'plate') {
      add(new THREE.CylinderGeometry(0.174, 0.142, 0.025, 22), body, 0, 0.014, 0);
      const rim = add(new THREE.TorusGeometry(0.165, 0.008, 6, 22), body, 0, 0.027, 0);
      rim.rotation.x = -Math.PI / 2;
      for (let i = 0; i < 5; i++) {
        const angle = i * Math.PI * 2 / 5;
        const portion = new THREE.Group();
        portion.position.set(Math.sin(angle) * .087, .048, Math.cos(angle) * .087);
        portion.rotation.y = angle;
        const food = new THREE.Mesh(new THREE.SphereGeometry(.044, 12, 8), filling);
        food.scale.set(.83, .68, 1.42);
        const herb = new THREE.Mesh(new THREE.SphereGeometry(.012, 7, 5), garnish);
        herb.scale.set(.64, .30, 1.72);
        herb.position.set(.01, .029, .008);
        portion.add(food, herb);
        root.add(portion);
        pieces.push(portion);
      }
    } else {
      const isCup = kind === 'cup';
      const profile = isCup ? [[0, 0], [0.075, 0], [0.078, 0.03], [0.10, 0.208], [0.093, 0.215], [0.085, 0.044], [0, 0.044]]
        : [[0, 0], [0.065, 0], [0.118, 0.037], [0.15, 0.103], [0.137, 0.109], [0.104, 0.049], [0, 0.038]];
      add(new THREE.LatheGeometry(profile.map(([x, y]) => new THREE.Vector2(x, y)), 24), body, 0, 0, 0);
      if (isCup) add(new THREE.TorusGeometry(0.052, 0.012, 7, 18), body, 0.109, 0.113, 0);
      const rim = add(new THREE.TorusGeometry(isCup ? 0.095 : 0.143, 0.008, 7, 24), garnish, 0, isCup ? 0.205 : 0.104, 0);
      rim.rotation.x = -Math.PI / 2;
      liquid = new THREE.Group();
      liquid.position.y = isCup ? 0.177 : 0.084;
      const top = new THREE.Mesh(new THREE.CircleGeometry(isCup ? 0.087 : 0.125, 24), filling);
      top.rotation.x = -Math.PI / 2;
      liquid.add(top);
      for (let i = 0; i < 4; i++) {
        const leaf = new THREE.Mesh(new THREE.BoxGeometry(0.009, 0.004, 0.022), garnish);
        leaf.position.set(Math.cos(i * 2) * 0.043, 0.002, Math.sin(i * 2) * 0.035);
        leaf.rotation.y = i * 2;
        liquid.add(leaf);
      }
      root.add(liquid);
    }
    root.userData.dish = { pieces, liquid, top: liquid?.position.y || 0 };
    return root;
  }

  const gait = {
    snowman: [0.66, 0.64, 1.08], elf: [1.05, 1.04, 0.93], gingerbread: [0.90, 0.96, 1.1],
    penguin: [0.52, 0.80, 1.4], santa: [0.76, 0.83, 1.0], polarbear: [0.74, 0.81, 1.12],
    deerboy: [0.99, 1.02, 0.96], treesprite: [0.56, 0.72, 1.18]
  };

  function poseAvatar(avatar, input, dt, elapsed) {
    const { leftArm, rightArm, leftLeg, rightLeg, bodyPivot, rest, rigType } = avatar;
    const profile = gait[rigType] || gait.elf;
    const blend = 1 - Math.exp(-Math.min(dt, 0.18) * 14);
    const lerp = THREE.MathUtils.lerp;
    const active = input.motion === 'walk' || input.motion === 'run';
    const speed = Math.max(0, input.speed || 0);
    const stride = Math.min(1, speed / 5);
    if (active) avatar.walkPhase += Math.min(0.5, speed * dt) * (4.0 + profile[2] * 0.55);
    const wave = Math.sin(avatar.walkPhase);
    let bob = Math.sin(elapsed * 2.6 + avatar.poseOffset) * 0.017;
    let lean = 0, roll = 0, arms = 0, spread = 0, a = 0, b = 0, footLift = 0;

    switch (input.motion) {
      case 'walk':
      case 'run':
        bob = Math.abs(wave) * stride * 0.043;
        lean = speed * 0.017;
        roll = wave * stride * 0.075 * profile[2];
        arms = wave * stride * 0.49 * profile[0];
        a = -wave * stride * 0.59 * profile[1];
        b = -a;
        footLift = stride * 0.075;
        break;
      case 'air': {
        const rising = (input.vertical || 0) > 0;
        bob = 0.02;
        a = rising ? -0.44 : -0.25;
        b = rising ? -0.32 : -0.22;
        arms = rising ? -0.55 : -0.41;
        spread = 0.20;
        lean = rising ? 0.19 : -0.08;
        break;
      }
      case 'seat':
      case 'thrill':
        bob = -0.045;
        a = b = -0.84;
        arms = input.motion === 'thrill' ? -1.1 - Math.sin(elapsed * 2.1) * 0.19 : -0.38;
        spread = input.motion === 'thrill' ? 0.18 : 0.045;
        lean = 0.03;
        break;
      case 'coaster':
        bob = -0.025;
        lean = 0.075;
        a = b = -1.28;
        arms = -0.73;
        // The stick arms originate much farther out than the sleeves and flippers.
        spread = rigType === 'snowman' ? -0.83
          : rigType === 'treesprite' || rigType === 'gingerbread' ? -0.39 : -0.19;
        break;
      case 'ski':
        bob = -0.08 - Math.min(0.12, (input.impact || 0) * 0.28);
        a = b = -0.25;
        arms = -0.42;
        spread = 0.22;
        lean = 0.20 + (input.bend || 0) * 0.19;
        roll = THREE.MathUtils.clamp(input.turn || 0, -0.26, 0.26);
        break;
      case 'eat':
        arms = -0.84 - Math.sin(elapsed * 6) * 0.16;
        lean = 0.10;
        break;
      case 'cook':
        arms = -0.80 + (input.bend || 0) * Math.sin(elapsed * 17) * 0.23;
        spread = 0.07;
        lean = 0.11;
        roll = Math.sin(elapsed * 7.5) * (input.bend || 0) * 0.07;
        break;
      case 'frozen':
        bob = 0;
        break;
    }
    if (input.motion !== 'ski' && input.motion !== 'coaster' && input.impact) {
      const impact = Math.min(1, input.impact);
      bob -= impact * 0.085;
      a -= impact * 0.23;
      b -= impact * 0.23;
      lean += impact * 0.11;
    }
    bodyPivot.position.y = lerp(bodyPivot.position.y, bob, blend);
    bodyPivot.rotation.x = lerp(bodyPivot.rotation.x, lean, blend);
    bodyPivot.rotation.z = lerp(bodyPivot.rotation.z, roll, blend);
    leftArm.rotation.x = lerp(leftArm.rotation.x, arms, blend);
    rightArm.rotation.x = lerp(rightArm.rotation.x, active ? -arms : arms, blend);
    leftArm.rotation.z = lerp(leftArm.rotation.z, -spread, blend);
    rightArm.rotation.z = lerp(rightArm.rotation.z, spread, blend);
    leftLeg.rotation.x = lerp(leftLeg.rotation.x, a, blend);
    rightLeg.rotation.x = lerp(rightLeg.rotation.x, b, blend);
    leftLeg.position.y = lerp(leftLeg.position.y, rest.legY + Math.max(0, wave) * footLift, blend);
    rightLeg.position.y = lerp(rightLeg.position.y, rest.legY + Math.max(0, -wave) * footLift, blend);
  }

  const cameraRay = new THREE.Ray();
  const cameraHit = new THREE.Vector3();
  function cameraClearance(boxes, x, y, z, lookX, lookY, lookZ) {
    cameraRay.origin.set(lookX, lookY, lookZ);
    const direction = cameraRay.direction.set(x - lookX, y - lookY, z - lookZ);
    const length = direction.length();
    if (length < 0.001) return 1;
    direction.multiplyScalar(1 / length);
    let best = length;
    for (const box of boxes) {
      if (box.containsPoint(cameraRay.origin) || !cameraRay.intersectBox(box, cameraHit)) continue;
      best = Math.min(best, cameraHit.distanceTo(cameraRay.origin) - 0.10);
    }
    return THREE.MathUtils.clamp(best / length, 0, 1);
  }

  window.SnowVillageFestival = { decorate, makeDish, poseAvatar, cameraClearance };
})();
