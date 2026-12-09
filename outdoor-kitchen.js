/* global THREE, SnowVillageFestival */
(() => {
  'use strict';

  const workSteps = {
    slice: ['切薄片','chop',1.45,3,.30,.72], dice:['切小丁','chop',1.25,4,.32,.66],
    knead:['揉面团','press',1.65,3,.26,.78], grate:['擦碎原料','chop',1.18,3,.25,.64],
    layer:['夹馅叠层','place',1.69,3,.36,.80], season:['撒上香料','pour',1.48,2,.35,.79],
    flip:['翻面','flip',2.40,2,.48,.74], sear:['煎至焦边','flip',2.66,2,.52,.77],
    steam:['合盖蒸熟','cover',3.02,1,.57,.82], bake:['烤至金黄','cover',3.56,1,.58,.84],
    toast:['烘出香气','flip',2.48,2,.45,.73], simmer:['低温收汁','stir',2.55,2,.43,.73],
    emulsify:['连续打匀','stir',1.48,4,.25,.69], infuse:['小火浸煮','stir',2.50,2,.43,.77],
    set:['入模定型','press',2.55,1,.56,.83], strain:['过滤果渣','pour',1.66,2,.40,.76],
    glaze:['均匀刷釉','press',1.58,2,.30,.69], skewer:['交错串签','place',1.32,4,.31,.73],
    shake:['摇匀冰饮','flip',1.61,3,.39,.79], crush:['压碎果肉','press',1.36,3,.29,.72],
    heat:['煮到起泡','stir',2.34,1,.49,.79], garnish:['摆上配菜','place',1.44,2,.34,.79],
    roll:['压实卷起','press',1.78,2,.36,.77]
  };
  const stepSequence = (steps) => steps.split(' ').map((step) => workSteps[step]);
  const kitchenPrep = {
    tomato_stew: stepSequence('dice simmer'),
    pumpkin_soup: stepSequence('steam crush emulsify'),
    berry_pie: stepSequence('knead layer'),
    blueberry_pie: stepSequence('crush simmer glaze'),
    spiced_punch: stepSequence('slice season infuse strain'),
    veggie_stew: stepSequence('slice dice sear')
  };
  const newRecipes = [
    ['pepper_skewer','彩椒茄子烤串',['pepper','eggplant'],'plate',0xa24829,'dice skewer sear season'],
    ['potato_rosti','洋葱土豆煎饼',['potato','onion'],'plate',0xc88b40,'grate emulsify flip garnish'],
    ['broccoli_buns','西兰花玉米蒸包',['broccoli','corn'],'plate',0xf0d292,'dice knead layer steam'],
    ['cucumber_pear','雪梨黄瓜冰饮',['cucumber','pear'],'cup',0x9cb956,'slice crush strain shake'],
    ['radish_pickle','甜醋萝卜花卷',['radish','carrot'],'plate',0xe7a64d,'slice season roll garnish'],
    ['pineapple_tart','菠萝焦糖酥塔',['pineapple','apple'],'pie',0xcc802a,'dice simmer layer bake'],
    ['grape_jelly','双葡萄果冻',['grape','green_grape'],'plate',0x9966bd,'crush strain heat set'],
    ['dragon_parfait','火龙果蓝莓雪杯',['dragonfruit','blueberry'],'cup',0xdb5989,'dice emulsify layer garnish'],
    ['cherry_glazed_peach','樱桃蜜桃烤盏',['cherry','peach'],'plate',0xe69d68,'slice infuse glaze bake'],
    ['watermelon_toast','西瓜草莓脆吐司',['watermelon','strawberry'],'plate',0xe2575f,'toast crush simmer layer']
  ].map(([id,name,ing,kind,color,steps]) => ({
    id,name,ing,kind,color,steps:stepSequence(steps)
  }));

  function makeOutdoorKitchenRig(root) {
    const scene = new THREE.Group();
    scene.name = 'Outdoor cooking tools';
    root.add(scene);
    const visible = new THREE.Group();
    scene.add(visible);
    const counterLight = new THREE.PointLight(0xffca89, 1.05, 4.5, 1.6);
    counterLight.position.set(-0.33, 2.48, 0.97);
    visible.add(counterLight);
    const oak = new THREE.MeshStandardMaterial({ color: 0x9d6140, roughness: 0.74 });
    const green = new THREE.MeshStandardMaterial({ color: 0x315746, roughness: 0.74 });
    const slate = new THREE.MeshStandardMaterial({ color: 0x30343a, roughness: 0.65 });
    const copper = new THREE.MeshStandardMaterial({ color: 0xbb6843, metalness: 0.66, roughness: 0.36 });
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
    const potX = -1.15, potZ = -0.45, liquidY = 1.588;
    const fallbackHearth = new THREE.Group();
    box(fallbackHearth, oak, potX, 0.55, -0.53, 1.68, 1.04, 1.18);
    box(fallbackHearth, slate, 0.95, 0.55, -0.55, 2.20, 1.05, 1.18);
    const defaultPot = sphere(fallbackHearth, copper, potX, 1.37, potZ, 0.35);
    defaultPot.scale.y = 0.78;
    ring(fallbackHearth, copper, potX, 1.58, potZ, 0.30, 0.023);
    scene.add(fallbackHearth);
    const liquid = mesh(visible, new THREE.CircleGeometry(0.274, 24), foodMat, potX, liquidY, potZ);
    liquid.rotation.x = -Math.PI / 2;
    const herbs = [];
    for (let i = 0; i < 9; i++) {
      const herb = box(visible, i % 3 ? green : ivory, potX, liquidY + 0.006, potZ, 0.041, 0.008, 0.019);
      herbs.push(herb);
    }
    const knob = new THREE.Group();
    knob.position.set(-0.81, 0.94, 0.112);
    scene.add(knob);
    const handle = mesh(knob, new THREE.CylinderGeometry(0.075, 0.082, 0.07, 14), slate, 0, 0, 0);
    handle.rotation.x = Math.PI / 2;
    box(knob, ivory, 0, 0.034, 0.039, 0.015, 0.054, 0.013);
    const ember = box(visible, fireMat, potX, 0.54, 0.124, 0.62, 0.38, 0.015);
    const servingX = 0.05, servingZ = -0.14;
    const bowlProfile = [[0, 0], [0.18, 0], [0.25, 0.07], [0.26, 0.145], [0.244, 0.145], [0.22, 0.075], [0.17, 0.035], [0, 0.035]];
    mesh(scene, new THREE.LatheGeometry(bowlProfile.map(([x, y]) => new THREE.Vector2(x, y)), 24), ivory, servingX, 1.075, servingZ);
    ring(scene, green, servingX, 1.224, servingZ, 0.252, 0.009);
    const served = mesh(visible, new THREE.CircleGeometry(0.221, 24), foodMat, servingX, 1.173, servingZ);
    served.rotation.x = -Math.PI / 2;
    const tool = new THREE.Group();
    visible.add(tool);
    const spoon = sphere(tool, copper, 0, 0, 0, 0.105);
    spoon.scale.set(1, 0.29, 0.92);
    const tongs = new THREE.Group();
    for (const side of [-1, 1]) {
      const jaw = box(tongs, copper, side * 0.037, 0.015, 0, 0.023, 0.21, 0.043);
      jaw.rotation.z = side * 0.21;
    }
    tool.add(tongs);
    const fill = sphere(tool, foodMat, 0, 0.023, 0, 0.083);
    fill.scale.y = 0.28;
    mesh(tool, new THREE.CylinderGeometry(0.014, 0.019, 0.53, 8), oak, 0, 0.28, 0);
    const glove = sphere(visible, mitten, 0, 0, 0, 0.133);
    glove.scale.set(0.80, 0.90, 1.21);
    const forearm = mesh(visible, new THREE.CylinderGeometry(0.10, 0.126, 1, 10), mitten, 0, 0, 0);
    const cuff = mesh(visible, new THREE.CylinderGeometry(0.106, 0.103, 0.059, 10), ivory, 0, 0, 0);
    const stream = mesh(visible, new THREE.CylinderGeometry(0.017, 0.022, 1, 8), foodGlow, 0, 0, 0);
    const board = new THREE.Group();
    board.position.set(0.53, 1.09, 0.20);
    box(board, oak, 0, 0, 0, 0.47, 0.055, 0.33);
    const prepFood = box(board, foodMat, 0, 0.056, 0, 0.19, 0.062, 0.14);
    visible.add(board);
    const tools = new THREE.Group();
    const blade = box(tools, copper, 0.040, 0.065, 0, 0.086, 0.18, 0.015);
    const scraper = box(tools, slate, 0, 0.038, 0, 0.125, 0.125, 0.033);
    box(tools, oak, 0, 0.245, 0, 0.049, 0.28, 0.052);
    const lid = mesh(tools, new THREE.CylinderGeometry(0.238, 0.259, 0.043, 24), copper, 0, 0, 0);
    visible.add(tools);
    const up = new THREE.Vector3(0, 1, 0), hand = new THREE.Vector3(), tip = new THREE.Vector3();
    const end = new THREE.Vector3(), vector = new THREE.Vector3();
    const idleHand = new THREE.Vector3(-0.04, 1.50, 1.23), idleTip = new THREE.Vector3(-0.24, 1.45, 0.72);
    const forearmEnd = new THREE.Vector3(0.43, 1.17, 2.68), knobHand = new THREE.Vector3(-0.83, 0.99, 0.23);
    const tipPot = new THREE.Vector3(potX, liquidY, potZ);
    const tipBowl = new THREE.Vector3(servingX, 1.34, servingZ);
    let hearthParts = [];
    function setActive(active) {
      visible.visible = active;
      for (const part of hearthParts) part.visible = !active;
      if (!active) knob.rotation.z = -Math.PI * 0.62;
    }
    function useHearthModel(model) {
      fallbackHearth.visible = false;
      hearthParts = ['Ladle', 'SoupSurface', 'Firebox'].map((name) => model.getObjectByName(name)).filter(Boolean);
      setActive(visible.visible);
    }
    setActive(false);
    function putLength(object, from, to) {
      vector.subVectors(to, from);
      object.position.copy(from).lerp(to, 0.5);
      object.scale.y = vector.length();
      if (object.scale.y > 0.001) object.quaternion.setFromUnitVectors(up, vector.normalize());
    }
    const blend = THREE.MathUtils.smoothstep;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)');

    function update(state, elapsed) {
      const u = Math.min(1, state.animTime / (state.animDuration || 1));
      let pour = 0, ladleVisible = true, fillsLadle = false;
      tip.copy(idleTip);
      hand.copy(idleHand);
      const solidDish = ['plate', 'pie'].includes(state.recipe.kind);
      board.visible = state.phase === 'recipe' || !!state.recipe.steps || (solidDish && state.phase === 'ladle');
      tools.visible = false;
      spoon.visible = true;
      tongs.visible = false;
      prepFood.scale.y = 1;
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
        spoon.visible = !solidDish;
        tongs.visible = Boolean(solidDish);
        end.copy(solidDish ? board.position : tipPot);
        if (solidDish) end.y += 0.092;
        tip.copy(idleTip).lerp(end, blend(u, 0, 0.27)).lerp(tipBowl, travel);
        tip.y += lift * (1 - retract) * (0.15 + Math.sin(travel * Math.PI) * 0.17);
        tip.lerp(idleTip, retract);
        hand.set(tip.x + 0.12, tip.y + 0.31 - travel * 0.20, tip.z + 0.44).lerp(idleHand, retract);
        pour = solidDish ? 0 : blend(u, 0.64, 0.72) * (1 - blend(u, 0.79, 0.86));
        fillsLadle = u >= 0.31 && u <= 0.78;
      } else if (state.animation && state.workflow) {
        const action = state.animation;
        const work = blend(u, 0, 0.23) * (1 - blend(u, 0.79, 1));
        const atPot = action === 'cover' || action === 'flip';
        tip.copy(idleTip).lerp(atPot ? tipPot : board.position, work);
        tip.y += work * (atPot ? 0.10 : 0.11);
        tip.y += Math.abs(Math.sin(u * Math.PI * (action === 'chop' ? 4 : 2))) * work * 0.12;
        tip.x += action === 'place' ? work * 0.11 : Math.sin(u * Math.PI * 2) * work * 0.053;
        hand.set(tip.x + 0.07, tip.y + 0.27, tip.z + 0.28).lerp(idleHand, 1 - work);
        ladleVisible = false;
        tools.visible = true;
        tools.position.copy(tip);
        tools.rotation.set(action === 'flip' ? work * (u - .5) * 2.0 : -0.29, 0, Math.sin(u * Math.PI * 2) * 0.12);
        blade.visible = action === 'chop';
        lid.visible = action === 'cover';
        scraper.visible = !blade.visible && !lid.visible;
        if (action === 'press') prepFood.scale.y = 1 - work * 0.30;
        if (action === 'pour') pour = work * 0.5;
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
      fill.scale.y = solidDish ? 0.56 : 0.28;
      served.visible = state.phase === 'ladle' && u > 0.68;
      served.scale.setScalar(0.18 + 0.82 * blend(u, 0.68, 0.86));
      stream.visible = pour > 0.015;
      if (stream.visible) {
        end.set(servingX, 1.18, servingZ);
        putLength(stream, tip, end);
        stream.scale.x = stream.scale.z = 0.58 + pour * 0.69;
      }
      const fire = state.phase === 'heat' ? 1 : state.phase === 'shutoff' ? 1 - blend(u, 0.39, 0.78) :
        state.phase === 'recipe' && state.hotStep ? 0.72 + state.value * 0.28 : 0;
      knob.rotation.z = -(1 - fire) * Math.PI * 0.62;
      ember.visible = fire > 0.015;
      counterLight.intensity = 0.64 + fire * 0.59;
      fireMat.color.setRGB(fire, fire * (0.32 + 0.08 * Math.sin(elapsed * 15)), fire * 0.06);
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
    }
    return { update, setActive, useHearthModel };
  }

  SnowVillageFestival.makeOutdoorKitchenRig = makeOutdoorKitchenRig;
  SnowVillageFestival.kitchenWorkshopRecipes = newRecipes;
  SnowVillageFestival.kitchenPrep = kitchenPrep;
})();
