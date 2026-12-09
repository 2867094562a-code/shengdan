/* global THREE, SnowVillageFestival */
(() => {
  'use strict';

  function makeKitchenStage() {
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x241813);
    scene.fog = new THREE.Fog(0x39241a, 8, 15);
    scene.add(new THREE.HemisphereLight(0xffe5be, 0x6c4635, 1.37));
    const key = new THREE.DirectionalLight(0xffc694, 1.14);
    key.position.set(2, 4.3, 3);
    scene.add(key);
    const camera = new THREE.PerspectiveCamera(43, 1, 0.055, 30);
    const viewTarget = new THREE.Vector3(0, 0.89, -0.12);
    const dark = new THREE.MeshStandardMaterial({ color: 0x623d2b, roughness: 0.85 });
    const oak = new THREE.MeshStandardMaterial({ color: 0x9d6140, roughness: 0.74 });
    const green = new THREE.MeshStandardMaterial({ color: 0x315746, roughness: 0.74 });
    const slate = new THREE.MeshStandardMaterial({ color: 0x30343a, roughness: 0.65 });
    const copper = new THREE.MeshStandardMaterial({ color: 0xbb6843, metalness: 0.66, roughness: 0.36 });
    const gold = new THREE.MeshStandardMaterial({ color: 0xe1ac65, metalness: 0.43, roughness: 0.44 });
    const ivory = new THREE.MeshStandardMaterial({ color: 0xfbdfab, roughness: 0.57 });
    const mitten = new THREE.MeshStandardMaterial({ color: 0x9d263b, roughness: 0.86 });
    const foodMat = new THREE.MeshStandardMaterial({ color: 0xd97136, roughness: 0.47 });
    const fireMat = new THREE.MeshBasicMaterial({ color: 0xff9348 });
    const foodGlow = new THREE.MeshBasicMaterial({ color: 0xf6ac56, transparent: true, opacity: 0.49 });
    function mesh(parent, shape, mat, x, y, z) {
      const object = new THREE.Mesh(shape, mat);
      object.position.set(x, y, z);
      parent.add(object);
      return object;
    }
    const box = (parent, mat, x, y, z, a, b, c) => mesh(parent, new THREE.BoxGeometry(a, b, c), mat, x, y, z);
    const sphere = (parent, mat, x, y, z, r) => mesh(parent, new THREE.SphereGeometry(r, 12, 8), mat, x, y, z);
    const ring = (parent, mat, x, y, z, r, tube) => {
      const object = mesh(parent, new THREE.TorusGeometry(r, tube, 7, 24), mat, x, y, z);
      object.rotation.x = -Math.PI / 2;
      return object;
    };
    box(scene, dark, 0, 1.4, -3.2, 9, 4, 0.16);
    const wallBand = new THREE.MeshStandardMaterial({ color: 0x573629, roughness: 0.93 });
    for (let i = 0; i < 6; i++) box(scene, wallBand, 0, i * 0.47, -3.08, 9, 0.024, 0.036);
    box(scene, oak, 0, 0.48, -0.16, 5.5, 0.33, 2.8);
    box(scene, green, -0.12, 0.658, 0.59, 1.88, 0.014, 0.44);
    for (let stripe = 0; stripe < 7; stripe++) box(scene, ivory, -0.92 + stripe * 0.265, 0.668, 0.59, 0.016, 0.004, 0.44);
    box(scene, green, 0, 1.83, -2.83, 3.28, 0.078, 0.58);
    for (let i = 0; i < 5; i++) {
      const x = -1.2 + i * 0.60;
      mesh(scene, new THREE.CylinderGeometry(0.10, 0.115, 0.27, 9), [copper, green, ivory][i % 3], x, 2, -2.7);
      ring(scene, gold, x, 2.14, -2.7, 0.095, 0.012);
    }
    const holidayLights = new THREE.MeshBasicMaterial({ color: 0xffd787 });
    for (let i = 0; i < 13; i++) {
      const x = (i - 6) * 0.245;
      const y = 1.79 - 0.17 * (1 - (x / 1.61) ** 2);
      const sprig = mesh(scene, new THREE.DodecahedronGeometry(0.12, 0), green, x, y, -2.48);
      sprig.scale.set(1.45, 0.68, 0.45);
      if (i % 2 === 0) mesh(scene, new THREE.OctahedronGeometry(0.035), holidayLights, x, y - 0.064, -2.39);
    }
    const potX = -0.38, potZ = -0.27, liquidY = 1.04;
    box(scene, slate, potX, 0.74, potZ, 1.38, 0.21, 1.07);
    ring(scene, slate, potX, 0.866, potZ, 0.42, 0.028);
    const profile = [[0, 0], [0.28, 0], [0.39, 0.13], [0.42, 0.27], [0.41, 0.3],
      [0.373, 0.278], [0.344, 0.11], [0.273, 0.039], [0, 0.039]];
    mesh(scene, new THREE.LatheGeometry(profile.map(([x, y]) => new THREE.Vector2(x, y)), 28), copper, potX, 0.85, potZ);
    ring(scene, gold, potX, 1.146, potZ, 0.417, 0.017);
    for (const side of [-1, 1]) ring(scene, copper, potX + side * 0.45, 1.01, potZ, 0.095, 0.018);
    const liquid = mesh(scene, new THREE.CircleGeometry(0.365, 28), foodMat, potX, liquidY, potZ);
    liquid.rotation.x = -Math.PI / 2;
    const herbs = [];
    for (let i = 0; i < 9; i++) {
      const herb = box(scene, i % 3 ? green : ivory, potX, liquidY + 0.006, potZ, 0.041, 0.008, 0.019);
      herbs.push(herb);
    }
    const knob = new THREE.Group();
    knob.position.set(0.14, 0.744, 0.296);
    scene.add(knob);
    const handle = mesh(knob, new THREE.CylinderGeometry(0.075, 0.082, 0.07, 14), slate, 0, 0, 0);
    handle.rotation.x = Math.PI / 2;
    box(knob, ivory, 0, 0.034, 0.039, 0.015, 0.054, 0.013);
    const flames = [];
    for (let i = 0; i < 9; i++) {
      const a = i * Math.PI * 2 / 9;
      flames.push(mesh(scene, new THREE.ConeGeometry(0.037, 0.12, 6), fireMat,
        potX + Math.cos(a) * 0.319, 0.90, potZ + Math.sin(a) * 0.319));
    }
    const servingX = 0.46, servingZ = 0.04;
    const bowlProfile = [[0, 0], [0.18, 0], [0.25, 0.07], [0.26, 0.145], [0.244, 0.145], [0.22, 0.075], [0.17, 0.035], [0, 0.035]];
    mesh(scene, new THREE.LatheGeometry(bowlProfile.map(([x, y]) => new THREE.Vector2(x, y)), 24), ivory, servingX, 0.656, servingZ);
    ring(scene, green, servingX, 0.805, servingZ, 0.252, 0.009);
    const served = mesh(scene, new THREE.CircleGeometry(0.221, 24), foodMat, servingX, 0.754, servingZ);
    served.rotation.x = -Math.PI / 2;
    const tool = new THREE.Group();
    scene.add(tool);
    const spoon = sphere(tool, copper, 0, 0, 0, 0.105);
    spoon.scale.set(1, 0.29, 0.92);
    const fill = sphere(tool, foodMat, 0, 0.023, 0, 0.083);
    fill.scale.y = 0.28;
    mesh(tool, new THREE.CylinderGeometry(0.014, 0.019, 0.53, 8), oak, 0, 0.28, 0);
    const glove = sphere(scene, mitten, 0, 0, 0, 0.133);
    glove.scale.set(0.80, 0.90, 1.21);
    const forearm = mesh(scene, new THREE.CylinderGeometry(0.10, 0.126, 1, 10), mitten, 0, 0, 0);
    const cuff = mesh(scene, new THREE.CylinderGeometry(0.106, 0.103, 0.059, 10), ivory, 0, 0, 0);
    const stream = mesh(scene, new THREE.CylinderGeometry(0.017, 0.022, 1, 8), foodGlow, 0, 0, 0);
    const up = new THREE.Vector3(0, 1, 0), hand = new THREE.Vector3(), tip = new THREE.Vector3();
    const end = new THREE.Vector3(), vector = new THREE.Vector3();
    const idleHand = new THREE.Vector3(0.65, 0.86, 1.09), idleTip = new THREE.Vector3(0.40, 0.93, 0.59);
    const forearmEnd = new THREE.Vector3(1.24, 0.66, 2.20), knobHand = new THREE.Vector3(0.168, 0.79, 0.43);
    const tipPot = new THREE.Vector3(potX, liquidY, potZ);
    const tipBowl = new THREE.Vector3(servingX, 0.92, servingZ);
    let aspectLast = 0;
    function putLength(object, from, to) {
      vector.subVectors(to, from);
      object.position.copy(from).lerp(to, 0.5);
      object.scale.y = vector.length();
      if (object.scale.y > 0.001) object.quaternion.setFromUnitVectors(up, vector.normalize());
    }
    const blend = THREE.MathUtils.smoothstep;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)');

    function draw(renderer, state, elapsed) {
      const aspect = innerWidth / Math.max(innerHeight, 1);
      if (aspect !== aspectLast) {
        aspectLast = aspect;
        camera.aspect = aspect;
        camera.fov = aspect < 0.75 ? 55 : 43;
        camera.position.set(0.02, 1.84, aspect < 0.72 ? 3.65 : 2.72);
        camera.lookAt(viewTarget);
        camera.updateProjectionMatrix();
      }
      const u = Math.min(1, state.animTime / (state.animDuration || 1));
      let pour = 0, ladleVisible = true, fillsLadle = false;
      tip.copy(idleTip);
      hand.copy(idleHand);
      if (state.animation === 'stir') {
        const reach = blend(u, 0, 0.25) * (1 - blend(u, 0.79, 1));
        tip.copy(idleTip).lerp(tipPot, reach);
        const angle = u * Math.PI * 4;
        const amplitude = reduce.matches ? 0.096 : 0.177;
        tip.x += Math.cos(angle) * reach * amplitude;
        tip.z += Math.sin(angle) * reach * amplitude;
        tip.y += reach * 0.013;
        hand.set(tip.x + 0.10, tip.y + 0.38, tip.z + 0.36).lerp(idleHand, 1 - reach);
      } else if (state.animation === 'shutoff') {
        const reach = blend(u, 0, 0.41) * (1 - blend(u, 0.72, 1));
        hand.copy(idleHand).lerp(knobHand, reach);
        hand.x += reach * Math.sin(u * Math.PI) * 0.016;
        ladleVisible = reach < 0.25;
      } else if (state.animation === 'ladle') {
        const lift = blend(u, 0.25, 0.49);
        const travel = blend(u, 0.40, 0.71);
        const retract = blend(u, 0.86, 1);
        tip.copy(idleTip).lerp(tipPot, blend(u, 0, 0.27)).lerp(tipBowl, travel);
        tip.y += lift * (1 - retract) * (0.15 + Math.sin(travel * Math.PI) * 0.17);
        tip.lerp(idleTip, retract);
        hand.set(tip.x + 0.12, tip.y + 0.31 - travel * 0.20, tip.z + 0.44).lerp(idleHand, retract);
        pour = blend(u, 0.64, 0.72) * (1 - blend(u, 0.79, 0.86));
        fillsLadle = u >= 0.31 && u <= 0.78;
      }
      tool.visible = ladleVisible;
      tool.position.copy(tip);
      vector.subVectors(hand, tip);
      if (vector.lengthSq() > 0) tool.quaternion.setFromUnitVectors(up, vector.normalize());
      glove.position.copy(hand);
      putLength(forearm, hand, forearmEnd);
      cuff.position.copy(hand).lerp(forearmEnd, 0.125);
      cuff.quaternion.copy(forearm.quaternion);
      fill.visible = fillsLadle;
      served.visible = state.phase === 'ladle' && u > 0.68;
      served.scale.setScalar(0.18 + 0.82 * blend(u, 0.68, 0.86));
      stream.visible = pour > 0.015;
      if (stream.visible) {
        end.set(servingX, 0.76, servingZ);
        putLength(stream, tip, end);
        stream.scale.x = stream.scale.z = 0.58 + pour * 0.69;
      }
      const fire = state.phase === 'heat' ? 1 : state.phase === 'shutoff' ? 1 - blend(u, 0.39, 0.78) : 0;
      knob.rotation.z = -(1 - fire) * Math.PI * 0.62;
      for (let i = 0; i < flames.length; i++) {
        flames[i].visible = fire > 0.015;
        flames[i].scale.y = fire * (0.62 + Math.sin(elapsed * 9 + i * 3) * 0.21 + state.value * 0.66);
      }
      for (let i = 0; i < herbs.length; i++) {
        const angle = i * 2.4 + elapsed * (fire > 0 ? 0.55 : 0.14) + (state.animation === 'stir' ? u * Math.PI * 3.6 : 0);
        const radius = 0.12 + (i % 3) * 0.073;
        const herb = herbs[i];
        herb.position.x = potX + Math.cos(angle) * radius;
        herb.position.z = potZ + Math.sin(angle) * radius;
        herb.rotation.y = angle;
      }
      foodMat.color.setHex(state.recipe.color);
      foodGlow.color.copy(foodMat.color);
      renderer.render(scene, camera);
    }
    return { draw };
  }

  SnowVillageFestival.makeKitchenStage = makeKitchenStage;
})();
