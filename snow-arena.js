/* global THREE, SnowVillageFestival */
(() => {
  'use strict';
  const origin = { x: 320, y: 32, z: 0 };
  const width = 64, depth = 48;
  const teams = { red: '红队', blue: '蓝队' };
  const modes = {
    beds: ['起床战争','保卫己方床。敌方失去床后，再击倒队员即可淘汰。'],
    duel: ['纯 PvP','两队争夺击倒分，先达到 12 分获胜。'],
    snow: ['雪球战争','用雪球从掩体间远程对战，先达到 12 次击倒。'],
    dig: ['掘地三尺','挖穿三层雪砖，让对手落入底部岩浆。'],
    gifts: ['礼物夺旗','拿走敌方礼物，带回自己基地，先夺得 3 份获胜。']
  };
  const weapons = {
    fist:['空手',1,.25], wood:['木剑',4,.625], gold:['金剑',4,.625],
    stone:['石剑',5,.625], copper:['铜剑',5,.625], iron:['铁剑',6,.625],
    diamond:['钻石剑',7,.625], netherite:['下界合金剑',8,.625],
    axe:['铁斧',9,1.111]
  };
  const armor = {
    none:['无护甲',[0,0,0,0],0,0],
    leather:['皮革',[1,3,2,1],0,0xa4744e], gold:['金甲',[2,5,3,1],0,0xe7b750],
    chain:['锁链',[2,5,4,1],0,0xb7c2d3], copper:['铜甲',[2,4,3,1],0,0xb36e53],
    iron:['铁甲',[2,6,5,2],0,0xa0b8c9], diamond:['钻石甲',[3,8,6,3],2,0x62d9dd],
    netherite:['下界合金甲',[3,8,6,3],3,0x605375]
  };
  const emptyKit = () => ({ weapon:'fist', gear:['none','none','none','none'] });
  const opposite = (team) => team === 'red' ? 'blue' : 'red';
  const teamSide = (team) => team === 'red' ? -1 : 1;
  const spawnAt = (team, mode, offset=0) => ({
    x: origin.x + teamSide(team) * (mode === 'dig' ? 17 : 25),
    y: origin.y + (mode === 'dig' ? 9 : 0), z: (offset - 1.5) * 2.05,
    yaw: team === 'red' ? -Math.PI/2 : Math.PI/2
  });
  const goal = (team) => ({ x: origin.x + teamSide(team)*27, y: origin.y, z: 0 });
  const dist = (a,b) => Math.hypot(a.x-b.x,a.z-b.z);
  const inside = (p) => p && Number.isFinite(p.x) && Number.isFinite(p.y) && Number.isFinite(p.z) &&
    Math.abs(p.x-origin.x) < width/2+.1 && Math.abs(p.z) < depth/2+.1 && p.y > origin.y-8 && p.y < origin.y+21;
  const tiles = { size: 2.4, columns: 24, rows: 18, levels: [0,4.5,9] };
  const layerSize = tiles.columns * tiles.rows;
  const tileX = (i) => origin.x + (i%tiles.columns-.5*(tiles.columns-1))*tiles.size;
  const tileZ = (i) => (Math.floor((i%layerSize)/tiles.columns)-.5*(tiles.rows-1))*tiles.size;
  function tileAt(x,z,level) {
    const column = Math.floor((x-origin.x)/tiles.size+tiles.columns*.5);
    const row = Math.floor(z/tiles.size+tiles.rows*.5);
    if (column<0 || column>=tiles.columns || row<0 || row>=tiles.rows) return -1;
    return level*layerSize + row*tiles.columns + column;
  }
  const cover = {
    beds:[[-17,6,4,2],[17,-6,4,2],[-7,-11,3,2],[7,11,3,2]],
    duel:[[-15,-11,3,3],[15,11,3,3],[0,-10,5,1.8],[0,10,5,1.8],[-7,4,2.5,2.5],[7,-4,2.5,2.5]],
    snow:[[-19,-7,1.8,5],[-19,7,1.8,5],[19,-7,1.8,5],[19,7,1.8,5],
      [-9,0,1.5,6],[9,0,1.5,6],[0,9,5,1.6],[0,-9,5,1.6]],
    gifts:[[-20,0,1.7,3.8],[20,0,1.7,3.8],[0,0,5,5],[-8,12,5,1.8],[8,-12,5,1.8]]
  };

  function damageAgainst(base, gear) {
    let points=0, toughness=0;
    gear.forEach((part,slot) => {
      points += armor[part][1][slot];
      toughness += armor[part][2];
    });
    const reduction = Math.min(20, Math.max(points/5, points - 4*base/(8+toughness)));
    return Math.round(base*(1-reduction/25)*100)/100;
  }

  function createRound(mode, serial=0) {
    return { mode, serial, phase:'lobby', score:{ red:0,blue:0 }, beds:{ red:true,blue:true },
      carriers:{ red:null,blue:null }, broken:[], players:{}, winner:null, ends:0 };
  }

  function createArena(scene, api, ui) {
    let round = createRound('duel');
    let nextSend = 0, nextAction = 0, active = false, renderedAt = 0;
    let previewMode = null;
    const fieldMode = () => previewMode || round.mode;
    let seenSpawn = -1, seenShot = 0, seenHit = 0, leftSerial = -1;
    let sequence = 0, seenSequence = 0;
    const combat = new Map();
    let broken = new Set();
    const localKit = emptyKit();
    const stage = new THREE.Group();
    stage.name = 'Aurora team arena';
    stage.position.set(origin.x,origin.y,origin.z);
    stage.visible = false;
    scene.add(stage);
    const scenery = new THREE.Group();
    stage.add(scenery);
    const sky = new THREE.Mesh(new THREE.SphereGeometry(104, 24, 16), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      vertexShader: `
        varying vec3 vSky;
        void main() {
          vSky = position;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }`,
      fragmentShader: `
        varying vec3 vSky;
        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
        }
        void main() {
          vec3 direction = normalize(vSky);
          float bearing = atan(direction.z, direction.x);
          float height = direction.y;
          vec3 midnight = mix(vec3(0.027, 0.074, 0.143), vec3(0.014, 0.022, 0.073),
            smoothstep(-0.10, 0.84, height));
          float arc = 0.31 + 0.09 * sin(bearing * 3.0) + 0.055 * sin(bearing * 7.0);
          float ribbon = exp(-abs(height - arc) * 15.0);
          float strands = 0.70 + 0.30 * sin(bearing * 29.0 + 4.0 * sin(bearing * 6.0));
          float violet = exp(-abs(height - arc - 0.11) * 12.0) * 0.24;
          vec2 starGrid = vec2(bearing * 77.0, height * 76.0);
          float star = step(0.966, hash(floor(starGrid))) *
            (1.0 - smoothstep(0.03, 0.18, length(fract(starGrid) - 0.5)));
          vec3 tint = midnight + ribbon * strands * vec3(0.02, 0.26, 0.22) +
            violet * vec3(0.17, 0.05, 0.24) + star * smoothstep(0.04, 0.30, height) * 0.52;
          gl_FragColor = vec4(tint, 1.0);
        }`
    }));
    sky.renderOrder = -10;
    stage.add(sky);
    const boxGeo = new THREE.BoxGeometry(1,1,1);
    const snowMat = new THREE.MeshStandardMaterial({color:0xcbddea,roughness:.92});
    const iceMat = new THREE.MeshStandardMaterial({color:0x91becd,roughness:.42});
    const timber = new THREE.MeshStandardMaterial({color:0x374a54,roughness:.86});
    const pine = new THREE.MeshStandardMaterial({color:0x367064,roughness:.82});
    const lava = new THREE.MeshBasicMaterial({color:0xff6b25});
    const red = new THREE.MeshStandardMaterial({color:0xb14455,roughness:.67});
    const blue = new THREE.MeshStandardMaterial({color:0x3975bb,roughness:.67});
    const warm = new THREE.MeshStandardMaterial({color:0xffd687,emissive:0x49331a});
    const projectile = new THREE.Mesh(new THREE.SphereGeometry(.15,10,7),snowMat);
    projectile.visible = false;
    stage.add(projectile);
    let tilesMesh=null, markers={}, renderedMode=null, displayedBroken=null;
    const cameraSolids = [];
    const intactTiles = new Set();
    const pose = new THREE.Object3D();
    const shotFrom=new THREE.Vector3(), shotTo=new THREE.Vector3();
    let shotTime=0;

    function slab(parent,x,y,z,w,h,d,mat) {
      const m=new THREE.Mesh(boxGeo,mat);
      m.position.set(x,y,z);
      m.scale.set(w,h,d);
      parent.add(m);
      return m;
    }
    function build(mode) {
      if (renderedMode===mode) return;
      renderedMode=mode;
      scenery.children.forEach(object => { if (object.isInstancedMesh) object.dispose?.(); });
      tilesMesh=null;
      scenery.clear();
      markers={};
      displayedBroken=null;
      if (mode==='dig') {
        slab(scenery,0,-4.7,0,width,.36,depth,lava);
        tilesMesh=new THREE.InstancedMesh(boxGeo,snowMat,layerSize*3);
        tilesMesh.frustumCulled=false;
        scenery.add(tilesMesh);
        for (let i=0;i<12;i++) slab(scenery,(i%6-2.5)*9,-4.47,(Math.floor(i/6)-.5)*31,4,.01,1.3,warm);
      } else {
        slab(scenery,0,-.33,0,width,.62,depth,snowMat);
        slab(scenery,0,-.009,0,.32,.018,depth,iceMat);
      }
      for(const side of [-1,1]) {
        const mat=side<0?red:blue, x=side*27, team=side<0?'red':'blue';
        slab(scenery,side*(width/2+.37),1,0,.7,3,depth+1,timber);
        slab(scenery,0,1,side*(depth/2+.37),width,3,.7,timber);
        slab(scenery,side*(width/2+.37),2.51,0,.79,.20,depth+1.1,snowMat);
        slab(scenery,0,2.51,side*(depth/2+.37),width,.20,.82,snowMat);
        for(const z of [-21,21]) {
          slab(scenery,side*29,2.35,z,.42,4.7,.42,mat);
          slab(scenery,side*29,4.46,z,.65,.57,.65,warm);
        }
        if (mode==='dig') continue;
        slab(scenery,x,.014,0,8,.028,15,mat);
        for(const z of [-6,6]) {
          slab(scenery,x,1.3,z,.28,2.6,.28,timber);
          slab(scenery,x,2.45,z,.28,.75,1.45,mat);
        }
        for(const z of [-17,17]) {
          slab(scenery,x,3.8,z,.46,2.0,1.35,mat);
          slab(scenery,x,4.9,z,.61,.20,1.57,warm);
          slab(scenery,x,2.4,z,.27,.52,1.04,pine);
        }
        if (mode==='beds' || mode==='gifts') {
          const marker=new THREE.Group();
          marker.position.set(x,0,0);
          scenery.add(marker);
          markers[team]=marker;
          if (mode==='beds') {
            slab(marker,0,.22,0,1.65,.44,2.5,timber);
            slab(marker,0,.51,0,1.52,.30,2.30,mat);
            slab(marker,0,.69,-.74,1.17,.17,.53,snowMat);
          } else {
            slab(marker,0,.36,0,.77,.72,.77,mat);
            slab(marker,0,.365,0,.82,.78,.145,warm);
            slab(marker,0,.366,0,.145,.78,.82,warm);
          }
        }
      }
      for(const [x,z,w,d] of cover[mode] || []) {
        const height=mode==='snow'?1.87:2.4;
        slab(scenery,x,height*.5,z,w,height,d,mode==='snow'?iceMat:timber);
        slab(scenery,x,height+.075,z,w+.1,.15,d+.1,snowMat);
      }
      const trims=new THREE.InstancedMesh(boxGeo,timber,60);
      const lamps=new THREE.InstancedMesh(boxGeo,warm,32);
      let trimCount=0, lampCount=0;
      function stamp(mesh,index,x,y,z,w,h,d) {
        pose.position.set(x,y,z);
        pose.scale.set(w,h,d);
        pose.updateMatrix();
        mesh.setMatrixAt(index,pose.matrix);
      }
      for (const side of [-1,1]) {
        for (let i=-7;i<=7;i++) {
          const x=i*4.25, z=side*(depth/2+.37);
          stamp(trims,trimCount++,x,2.78,z,.75,.38,.84);
          if (i%2===0) stamp(lamps,lampCount++,x,3.11,z,.33,.34,.33);
        }
        for (let i=-5;i<=5;i++) {
          const x=side*(width/2+.37), z=i*4.15;
          stamp(trims,trimCount++,x,2.78,z,.83,.38,.73);
          if (i%2===0) stamp(lamps,lampCount++,x,3.11,z,.33,.34,.33);
        }
      }
      trims.count=trimCount;
      lamps.count=lampCount;
      scenery.add(trims,lamps);
      scenery.updateWorldMatrix(true, true);
      cameraSolids.length = 0;
      for (const piece of scenery.children) {
        if (piece.isMesh && !piece.isInstancedMesh) {
          cameraSolids.push(new THREE.Box3().setFromObject(piece).expandByScalar(0.18));
        }
      }
    }

    function terrainVisibility() {
      const displayedTiles = previewMode ? intactTiles : broken;
      if(tilesMesh && displayedBroken!==displayedTiles) {
        let count=0;
        for (let i=0;i<layerSize*3;i++) {
          if (displayedTiles.has(i)) continue;
          pose.position.set(tileX(i)-origin.x,tiles.levels[Math.floor(i/layerSize)]-.25,tileZ(i));
          pose.scale.set(tiles.size-.025,.50,tiles.size-.025);
          pose.updateMatrix();
          tilesMesh.setMatrixAt(count++,pose.matrix);
        }
        tilesMesh.count=count;
        tilesMesh.instanceMatrix.needsUpdate=true;
        displayedBroken=displayedTiles;
      }
      for (const team of Object.keys(teams)) if (markers[team]) {
        markers[team].visible=Boolean(previewMode) || (round.mode==='beds'?round.beds[team]:!round.carriers[team]);
      }
    }

    function floorAt(x,z,foot) {
      if (fieldMode()!=='dig') return origin.y;
      for(let level=2;level>=0;level--) {
        const y=origin.y+tiles.levels[level];
        const index=tileAt(x,z,level);
        if(foot>=y-.32 && index>=0 && (previewMode || !broken.has(index))) return y;
      }
      return origin.y-4.5;
    }

    function collides(x,z,radius,mode=fieldMode()) {
      if (Math.abs(x-origin.x)>width/2-radius || Math.abs(z)>depth/2-radius) return true;
      return (cover[mode]||[]).some(([cx,cz,w,d])=>Math.abs(x-origin.x-cx)<w/2+radius && Math.abs(z-cz)<d/2+radius);
    }

    function cameraFraction(x, y, z, lookX, lookY, lookZ) {
      const fraction = SnowVillageFestival.cameraClearance(cameraSolids, x, y, z, lookX, lookY, lookZ);
      if (fieldMode() !== 'dig' || lookY === y) return fraction;
      let best = fraction;
      for (const [level, height] of tiles.levels.entries()) {
        const plane = origin.y + height + (lookY < y ? -0.68 : 0.18);
        const t = (plane - lookY) / (y - lookY);
        if (t <= 0 || t >= best) continue;
        const key = tileAt(THREE.MathUtils.lerp(lookX, x, t), THREE.MathUtils.lerp(lookZ, z, t), level);
        if (key >= 0 && (previewMode || !broken.has(key))) best = t;
      }
      return best;
    }

    const me = () => round.players[api.id()];
    const clock = () => Date.now();
    const feetOf = (id) => api.position(id);
    const playerIds = () => Object.keys(round.players);
    function publish() {
      nextSend=performance.now()+1700;
      if(api.connected()) api.send({ action:'snapshot', sequence:++sequence, round });
      refresh();
    }
    function message(action, fields={}) {
      const packet={ action, ...fields };
      if (api.host()) command(api.id(),packet);
      else if (api.connected()) api.send(packet);
      else api.notify('请先建立或加入联机房间');
    }
    function spawn(player) {
      player.hp=20;
      player.deadAt=0;
      player.spawn++;
      player.invulnerable=clock()+1800;
    }
    function finish(team) {
      round.phase='done';
      round.winner=team;
    }
    function checkElimination() {
      if (!['beds','dig'].includes(round.mode)) return;
      const redAlive = playerIds().some(id=>round.players[id].team==='red' && !round.players[id].out);
      const blueAlive = playerIds().some(id=>round.players[id].team==='blue' && !round.players[id].out);
      if (!redAlive || !blueAlive) finish(redAlive ? 'red' : blueAlive ? 'blue' : null);
    }
    function down(id, scorer, now) {
      const target=round.players[id];
      target.hp=0;
      for(const team in teams) if(round.carriers[team]===id) round.carriers[team]=null;
      if (round.mode==='dig' || (round.mode==='beds' && !round.beds[target.team])) {
        target.out=true;
        checkElimination();
      } else {
        target.deadAt=now+1750;
      }
      if(scorer && ['duel','snow'].includes(round.mode)) {
        round.score[scorer.team]++;
        if(round.score[scorer.team]>=12) finish(scorer.team);
      }
    }
    function validKit(kit) {
      return kit && Object.hasOwn(weapons,kit.weapon) && Array.isArray(kit.gear) && kit.gear.length===4 &&
        kit.gear.every(part=>Object.hasOwn(armor,part));
    }
    function clearLine(from,to) {
      const steps=Math.ceil(dist(from,to)/.4);
      for(let i=1;i<steps;i++) {
        const u=i/steps;
        if(collides(from.x+(to.x-from.x)*u,from.z+(to.z-from.z)*u,.05,round.mode)) return false;
      }
      return true;
    }
    function dig(from,aim) {
      const level=tiles.levels.findIndex(y=>Math.abs(origin.y+y-from.y)<.75);
      if(level<0 || aim[1]>-.04) return false;
      const travel=Math.min(4.9,1.62/-aim[1]);
      const id=tileAt(from.x+aim[0]*travel,from.z+aim[2]*travel,level);
      if(id<0 || broken.has(id)) return false;
      broken.add(id);
      round.broken=[...broken];
      displayedBroken=null;
      return true;
    }
    function attack(id,player,rawAim,now) {
      if (!Array.isArray(rawAim) || rawAim.length!==3 || rawAim.some(x=>!Number.isFinite(x))) return false;
      const length=Math.hypot(...rawAim);
      if(length<.6 || length>1.6) return false;
      const aim=rawAim.map(x=>x/length), from=feetOf(id);
      if(!inside(from) || player.hp<=0) return false;
      const charge=combat.get(id) || { attack:0, received:0 };
      const [,base,seconds]=weapons[player.kit.weapon];
      const interval=round.mode==='snow'?.82:round.mode==='dig'?.38:seconds;
      if(now-charge.attack<interval*1000-28) return false;
      charge.attack=now;
      combat.set(id,charge);
      if(round.mode==='dig') return dig(from,aim);
      if(round.mode==='beds' && round.beds[opposite(player.team)]) {
        const bed=goal(opposite(player.team));
        const dx=bed.x-from.x, dz=bed.z-from.z;
        if(Math.hypot(dx,dz)<3.15 && dx*aim[0]+dz*aim[2]>.25) {
          round.beds[opposite(player.team)]=false;
          return true;
        }
      }
      const isSnow=round.mode==='snow', reach=isSnow?27:3.1;
      let best=null, closest=reach;
      for(const oid of playerIds()) {
        const target=round.players[oid], pos=feetOf(oid);
        if(target.team===player.team || target.hp<=0 || target.invulnerable>now || !inside(pos)) continue;
        const dx=pos.x-from.x, dy=pos.y-from.y-.28, dz=pos.z-from.z;
        const along=dx*aim[0]+dy*aim[1]+dz*aim[2];
        if(along<=0 || along>=closest) continue;
        const spread=Math.hypot(dx-along*aim[0],dy-along*aim[1],dz-along*aim[2]);
        if(spread>(isSnow?.68:.84) || !clearLine(from,pos)) continue;
        closest=along;
        best=oid;
      }
      if(isSnow) {
        round.shot={ seq:(round.shot?.seq||0)+1, from:[from.x,from.y+1.4,from.z],
          to:[from.x+aim[0]*closest,from.y+1.4+aim[1]*closest,from.z+aim[2]*closest] };
      }
      if(!best) return isSnow;
      const target=round.players[best];
      const received=combat.get(best) || { attack:0, received:0 };
      if(now-received.received<480) return isSnow;
      received.received=now;
      combat.set(best,received);
      target.hp=Math.max(0,Math.round((target.hp-(isSnow?4:damageAgainst(base,target.kit.gear)))*100)/100);
      const direction=feetOf(best);
      const force=(target.kit.gear.filter(piece=>piece==='netherite').length*.10);
      const horizontal=Math.max(.01,dist(from,direction));
      round.hit={ seq:(round.hit?.seq||0)+1, id:best,
        x:(direction.x-from.x)/horizontal * (1-force), z:(direction.z-from.z)/horizontal * (1-force) };
      if (!target.hp) down(best,player,now);
      return true;
    }
    function command(id,packet) {
      if(!api.host() || !/^p_[a-z0-9]{1,16}$/.test(id)) return;
      const { action }=packet;
      const player=round.players[id];
      if(action==='sync') { publish(); return; }
      if(action==='join' && round.phase==='lobby' && Object.hasOwn(teams,packet.team)) {
        if(!player && (playerIds().length>=8 || !api.member(id))) return;
        const count=playerIds().filter(other=>other!==id && round.players[other].team===packet.team).length;
        if(count>=4) return;
        round.players[id]={ team:packet.team, name:api.name(id),
          hp:20, spawn:0, out:false, deadAt:0, invulnerable:0, kit:validKit(packet.kit)?packet.kit:emptyKit() };
      } else if(action==='kit' && player && round.phase==='lobby' && validKit(packet.kit)) {
        player.kit=packet.kit;
      } else if(action==='mode' && id===api.id() && round.phase==='lobby' && Object.hasOwn(modes,packet.mode)) {
        round.mode=packet.mode;
      } else if(action==='start' && id===api.id() && round.phase==='lobby') {
        if(!Object.keys(teams).every(team=>playerIds().some(pid=>round.players[pid].team===team))) return;
        round.serial++;
        round.phase='live';
        round.ends=clock()+300000;
        for(const p of Object.values(round.players)) spawn(p);
      } else if((action==='exit' || action==='disconnect') && player) {
        delete round.players[id];
        combat.delete(id);
        for(const team in teams) if(round.carriers[team]===id) round.carriers[team]=null;
        if(round.phase==='live' && !Object.keys(teams).every(team=>playerIds().some(pid=>round.players[pid].team===team))) {
          const remaining=Object.values(round.players).find(p=>!p.out);
          finish(remaining?.team || null);
        } else if(round.phase==='live') checkElimination();
      } else if(action==='reset' && id===api.id() && round.phase==='done') {
        const members=round.players;
        round=createRound(round.mode,round.serial);
        round.players=members;
        for(const p of Object.values(members)) { p.hp=20; p.spawn=0; p.out=false; p.deadAt=0; p.invulnerable=0; }
        broken=new Set();
        combat.clear();
      } else if(action==='attack' && player && round.phase==='live') {
        if(!attack(id,player,packet.aim,clock())) return;
      } else return;
      publish();
    }
    function receive(packet, trustedHost) {
      if(packet.action==='snapshot') {
        if(!api.host() && trustedHost && packet.round && Object.hasOwn(modes,packet.round.mode) &&
            Number.isSafeInteger(packet.sequence) && packet.sequence>seenSequence) {
          seenSequence=packet.sequence;
          round=packet.round;
          if(round.broken.length!==broken.size || round.phase==='lobby') broken=new Set(round.broken);
          refresh();
        }
      } else if(api.host()) command(packet.id,packet);
    }

    const setText=(el,text) => { if(el.textContent!==text) el.textContent=text; };
    const setOptions=(select, choices) => {
      for(const [key,label] of choices) {
        const option=document.createElement('option');
        option.value=key;
        option.textContent=label;
        select.appendChild(option);
      }
    };
    const weaponSelect=ui.modal.querySelector('[data-arena-weapon]');
    const gearSelects=[...ui.modal.querySelectorAll('[data-arena-gear]')];
    const modeSelect=ui.modal.querySelector('[data-arena-mode]');
    const description=ui.modal.querySelector('[data-arena-description]');
    const roster=ui.modal.querySelector('[data-arena-roster]');
    const startButton=ui.modal.querySelector('[data-arena-start]');
    const nextButton=ui.modal.querySelector('[data-arena-next]');
    const teamButtons=[...ui.modal.querySelectorAll('[data-arena-team]')];
    const score=ui.hud.querySelector('[data-arena-score]');
    const health=ui.hud.querySelector('[data-arena-hp]');
    const fill=ui.hud.querySelector('[data-arena-fill]');
    const actionButton=ui.hud.querySelector('[data-arena-action]');
    const previewButton=ui.modal.querySelector('[data-arena-preview]');
    const previewSelect=ui.modal.querySelector('[data-arena-preview-mode]');
    const previewControls=previewButton.closest('.festival-row');
    const exitButton=ui.modal.querySelector('[data-arena-leave]');
    const hint=ui.hud.querySelector('[data-arena-hint]');
    setOptions(modeSelect,Object.entries(modes).map(([key,[label]])=>[key,label]));
    setOptions(previewSelect,Object.entries(modes).map(([key,[label]])=>[key,label]));
    previewSelect.value='duel';
    setOptions(weaponSelect,Object.entries(weapons).map(([key,[label]])=>[key,label]));
    gearSelects.forEach(select=>setOptions(select,Object.entries(armor).map(([key,[label]])=>[key,label])));
    function sendKit() {
      localKit.weapon=weaponSelect.value;
      localKit.gear=gearSelects.map(select=>select.value);
      if(api.connected()) message('kit',{ kit:{ weapon:localKit.weapon, gear:[...localKit.gear] } });
    }
    weaponSelect.addEventListener('change',sendKit);
    gearSelects.forEach(select=>select.addEventListener('change',sendKit));
    modeSelect.addEventListener('change',()=>message('mode',{ mode:modeSelect.value }));
    teamButtons.forEach(button=>button.addEventListener('click',()=>message('join',{
      team:button.dataset.arenaTeam,kit:{ weapon:localKit.weapon, gear:[...localKit.gear] }
    })));
    startButton.addEventListener('click',()=>message('start'));
    nextButton.addEventListener('click',()=>message('reset'));
    ui.modal.querySelector('[data-arena-close]').addEventListener('click',()=>{ ui.modal.hidden=true; });
    exitButton.addEventListener('click',exit);
    previewButton.addEventListener('click',() => {
      if (active || !Object.hasOwn(modes,previewSelect.value)) return;
      previewMode=previewSelect.value;
      build(previewMode);
      terrainVisibility();
      stage.visible=true;
      projectile.visible=false;
      shotTime=0;
      ui.modal.hidden=true;
      api.teleport(spawnAt('red',previewMode,1));
      setText(score,'单人看地图 · '+modes[previewMode][0]);
      setText(hint,modes[previewMode][1]);
      refresh();
    });
    ui.hud.querySelector('[data-arena-menu]').addEventListener('click',()=>open());
    actionButton.addEventListener('click',act);

    function open() {
      api.release();
      ui.modal.hidden=false;
      if(api.connected() && !api.host()) message('sync');
      refresh();
      ui.modal.querySelector('[data-arena-close]').focus({preventScroll:true});
    }
    function exit() {
      if (previewMode) {
        previewMode=null;
        stage.visible=false;
        ui.modal.hidden=true;
        api.leave();
        refresh();
        return;
      }
      leftSerial=round.serial;
      if(me()) message('exit');
      if(active) api.leave();
      active=false;
      stage.visible=false;
      ui.hud.hidden=true;
      ui.modal.hidden=true;
    }
    function clear() {
      if(active || previewMode) api.leave();
      active=false;
      previewMode=null;
      seenSpawn=-1;
      seenShot=0;
      seenHit=0;
      leftSerial=-1;
      sequence=seenSequence=0;
      stage.visible=false;
      ui.hud.hidden=true;
      ui.modal.hidden=true;
      round=createRound('duel');
      broken=new Set();
      combat.clear();
    }
    function refresh() {
      const own=me(), isHost=api.host(), connected=api.connected(), lobby=round.phase==='lobby';
      previewControls.hidden=active;
      setText(exitButton,previewMode?'返回雪村':'退出比赛');
      modeSelect.value=round.mode;
      modeSelect.disabled=!isHost || !lobby;
      const gearAllowed=lobby && round.mode!=='dig' && round.mode!=='snow';
      [weaponSelect,...gearSelects].forEach(el=>el.disabled=!gearAllowed);
      setText(description,modes[round.mode][1]);
      for(const button of teamButtons) {
        const team=button.dataset.arenaTeam;
        button.disabled=!connected || !lobby || (own?.team!==team && Object.values(round.players).filter(p=>p.team===team).length>=4);
        button.setAttribute('aria-pressed',String(own?.team===team));
      }
      startButton.hidden=!isHost || !lobby;
      startButton.disabled=!Object.keys(teams).every(team=>Object.values(round.players).some(p=>p.team===team));
      nextButton.hidden=!isHost || round.phase!=='done';
      setText(roster,!connected ? '先通过「联机」建立或加入房间。' :
        Object.entries(teams).map(([team,name])=>name+' · '+(Object.values(round.players)
          .filter(p=>p.team===team).map(p=>p.name).join('、') || '等待加入')).join('　|　')+
          (round.phase==='done' ? '　·　'+(teams[round.winner] ? teams[round.winner]+'获胜' : '平局') : ''));
      ui.hud.hidden=!active && !previewMode;
      health.parentElement.hidden=Boolean(previewMode);
      actionButton.hidden=Boolean(previewMode);
    }

    function act() {
      if (!active || !ui.modal.hidden || round.phase!=='live' || !me()?.hp) return false;
      actionButton.blur();
      const now=performance.now(), interval=round.mode==='dig'?.38:round.mode==='snow'?.82:weapons[me().kit.weapon][2];
      if (now<nextAction) return true;
      nextAction=now+interval*1000;
      if (round.mode!=='dig' && round.mode!=='snow') api.swing();
      message('attack',{ aim:api.aim() });
      return true;
    }

    function tick(now,dt) {
      if(api.host() && round.phase==='live') {
        const at=clock();
        let updated=false;
        for(const id of playerIds()) {
          if(round.phase!=='live') break;
          const p=round.players[id], pos=feetOf(id);
          if (p.deadAt && at>=p.deadAt) { spawn(p); updated=true; }
          if (p.hp<=0 || !inside(pos)) continue;
          if (round.mode==='dig' && pos.y<origin.y-3.65) { down(id,null,at); updated=true; }
          if (round.mode==='gifts') {
            const other=opposite(p.team);
            if (!round.carriers[other] && dist(pos,goal(other))<1.7) {
              round.carriers[other]=id;
              updated=true;
            } else if(round.carriers[other]===id && dist(pos,goal(p.team))<2.1) {
              round.carriers[other]=null;
              round.score[p.team]++;
              if(round.score[p.team]>=3) finish(p.team);
              updated=true;
            }
          }
        }
        if (round.phase==='live' && at>=round.ends) {
          const count=(team)=>['beds','dig'].includes(round.mode)
            ? Object.values(round.players).filter(p=>p.team===team && !p.out).length : round.score[team];
          const r=count('red'), b=count('blue');
          finish(r===b ? null:r>b?'red':'blue');
          updated=true;
        }
        if(updated) publish();
      }
      if(api.host() && now>=nextSend && playerIds().length) publish();
      const own=me(), shouldEnter=!!own && round.phase!=='lobby' && round.serial!==leftSerial;
      if(shouldEnter && !active) {
        previewMode=null;
        active=true;
        seenSpawn=-1;
        seenShot=0;
        seenHit=0;
        nextAction=0;
        ui.modal.hidden=true;
        stage.visible=true;
        build(round.mode);
        refresh();
      } else if(!shouldEnter && active) {
        active=false;
        stage.visible=false;
        api.leave();
        refresh();
      }
      if(!active) return;
      if (round.hit && round.hit.seq!==seenHit) {
        seenHit=round.hit.seq;
        if (round.hit.id===api.id() && own.hp>0) api.knockback(round.hit.x,round.hit.z);
      }
      if(own.spawn!==seenSpawn && own.hp>0) {
        seenSpawn=own.spawn;
        const squad=playerIds().filter(id=>round.players[id].team===own.team).sort();
        api.teleport(spawnAt(own.team,round.mode,squad.indexOf(api.id())));
      }
      terrainVisibility();
      if(round.shot && round.shot.seq!==seenShot) {
        seenShot=round.shot.seq;
        shotFrom.fromArray(round.shot.from).sub(stage.position);
        shotTo.fromArray(round.shot.to).sub(stage.position);
        shotTime=.01;
      }
      projectile.visible=shotTime>0;
      if(shotTime) {
        const t=Math.min(1,shotTime/.28);
        projectile.position.copy(shotFrom).lerp(shotTo,t);
        projectile.position.y+=Math.sin(t*Math.PI)*.40;
        shotTime=t<1?shotTime+dt:0;
      }
      if (now-renderedAt<100) return;
      renderedAt=now;
      const seconds=Math.max(0,Math.ceil((round.ends-clock())/1000));
      const time=String(Math.floor(seconds/60))+':'+String(seconds%60).padStart(2,'0');
      const total=round.mode==='beds' ? Object.keys(teams).map(t=>teams[t]+' '+(round.beds[t]?'床完好':'床已破')).join(' · ') :
        round.mode==='dig' ? '场上 '+Object.values(round.players).filter(p=>!p.out).length+' 人' :
        round.score.red+' 红  ·  蓝 '+round.score.blue;
      setText(score,modes[round.mode][0]+' · '+total+' · '+time);
      setText(health,own.hp+'/20 HP');
      fill.style.width=(own.hp*5)+'%';
      setText(hint,round.phase==='done'?(teams[round.winner]?teams[round.winner]+'获胜':'平局'):
        own.out?'已淘汰 · 可观战':own.deadAt?'等待复活':
        round.mode==='dig'?'低头瞄准雪砖':round.mode==='gifts' && round.carriers[opposite(own.team)]===api.id()?'礼物在手，回到己方基地':teams[own.team]);
      const verb=round.mode==='dig'?'挖雪':round.mode==='snow'?'投雪球':'攻击';
      setText(actionButton,verb);
      actionButton.disabled=!own.hp || round.phase!=='live' || now<nextAction;
    }

    const gearMaterials=new Map();
    const crownGeo=new THREE.CylinderGeometry(.268,.302,.13,14,1,true);
    const capGeo=new THREE.SphereGeometry(.28,14,8,0,Math.PI*2,0,Math.PI*.47);
    function gearMaterial(id) {
      if(!gearMaterials.has(id)) gearMaterials.set(id,new THREE.MeshStandardMaterial({
        color:armor[id][3],metalness:id==='leather'?.12:.64,roughness:.47
      }));
      return gearMaterials.get(id);
    }
    function dress(avatar,id) {
      const p=round.players[id], equipped=active && p && p.hp>0 && round.phase!=='lobby';
      const objective=equipped && round.carriers[opposite(p.team)]===id;
      const key=equipped ? [p.team,p.kit.weapon,...p.kit.gear,objective,round.mode].join('|') : '';
      if(avatar.arenaKitKey===key) return;
      avatar.arenaKitKey=key;
      avatar.arenaKit?.forEach(group=>group.removeFromParent());
      avatar.arenaKit=[];
      if(!equipped) return;
      function mount(parent,x,y,z) {
        const group=new THREE.Group();
        group.position.set(x,y,z);
        parent.add(group);
        avatar.arenaKit.push(group);
        return group;
      }
      const teamMat=p.team==='red'?red:blue;
      const [head,body,legs,boots]=p.kit.gear;
      const depth = { snowman:.34, elf:.25, gingerbread:.15, penguin:.31, santa:.40,
        polarbear:.37, deerboy:.29, treesprite:.32 }[avatar.rigType] || .33;
      const colorMark=mount(avatar.bodyPivot,0,.90,depth+(body==='none'?.025:.092));
      slab(colorMark,0,0,0,.29,.078,.031,teamMat);
      if(head!=='none') {
        const h={snowman:1.55,elf:1.43,gingerbread:1.45,penguin:1.38,santa:1.45,polarbear:1.38,deerboy:1.48,treesprite:1.76}[avatar.rigType] || 1.45;
        const shell=mount(avatar.bodyPivot,0,h,0);
        shell.add(new THREE.Mesh(crownGeo,gearMaterial(head)));
        const top=new THREE.Mesh(capGeo,gearMaterial(head));
        top.position.y=.04;
        shell.add(top);
        for(const side of [-1,1]) slab(shell,side*.225,-.04,.092,.09,.20,.16,gearMaterial(head));
      }
      if(body!=='none') {
        const jacket=mount(avatar.bodyPivot,0,.86,0);
        slab(jacket,0,0,depth+.031,.50,.32,.095,gearMaterial(body));
        slab(jacket,0,0,-depth-.021,.47,.28,.086,gearMaterial(body));
        for(const arm of [avatar.leftArm,avatar.rightArm]) {
          const shoulder=mount(arm,0,-.045,0);
          slab(shoulder,0,0,0,.24,.20,.25,gearMaterial(body));
        }
      }
      for(const pivot of [avatar.leftLeg,avatar.rightLeg]) {
        if(legs!=='none') slab(mount(pivot,0,-.04,.071),0,0,0,.175,.17,.12,gearMaterial(legs));
        if(boots!=='none') slab(mount(pivot,0,-.17,.046),0,0,0,.20,.16,.27,gearMaterial(boots));
      }
      if(round.mode!=='dig' && round.mode!=='snow' && p.kit.weapon!=='fist') {
        const grip=mount(avatar.rightArm,.028,-.34,.12);
        grip.rotation.x=-.78;
        slab(grip,0,0,0,.063,.16,.073,timber);
        slab(grip,0,.095,0,.23,.046,.067,warm);
        const mat=gearMaterial(Object.hasOwn(armor,p.kit.weapon)?p.kit.weapon:'iron');
        slab(grip,p.kit.weapon==='axe'?.15:0,p.kit.weapon==='axe'?.29:.35,0,p.kit.weapon==='axe'?.31:.115,p.kit.weapon==='axe'?.22:.48,.046,mat);
      }
      if(objective) slab(mount(avatar.bodyPivot,0,.82,-.49),0,0,0,.38,.38,.34,warm);
    }

    return { open,exit,clear,receive,tick,dress,act,floorAt,collides,cameraFraction,
      active:()=>active || Boolean(previewMode), playing:()=>active, previewing:()=>Boolean(previewMode),
      showing:()=>!ui.modal.hidden, player:(id)=>round.players[id],
      remoteLeft:(id)=>{if(api.host()) command(id,{action:'disconnect'});},
      closeMenu:()=>{ui.modal.hidden=true;} };
  }

  Object.assign(SnowVillageFestival,{ createArena, arenaDamageAgainst:damageAgainst, arenaFootprint:inside });
})();
