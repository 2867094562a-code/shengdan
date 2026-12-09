/* global THREE, SnowVillageFestival */
(() => {
  'use strict';
  const flowers = [
    ['poinsettia','圣诞一品红',0xb52c42,7,2,0.62], ['helleborus','雪地铁筷子',0xf0dfbb,5,1,0.42],
    ['snowdrop','雪滴花',0xe4f8ff,3,1,0.36], ['crocus','紫番红花',0x8450bf,6,1,0.35],
    ['tulip','冬日郁金香',0xee6c8a,6,1,0.64], ['daffodil','金盏水仙',0xffd451,6,1,0.61],
    ['camellia','山茶花',0xd74460,9,3,0.53], ['hyacinth','蓝风信子',0x6c78dd,5,1,0.70],
    ['pansy','紫金三色堇',0x6837ac,5,1,0.39], ['chrysanthemum','暖橙冬菊',0xe99548,12,3,0.55]
  ].map(([id,name,col,petals,rings,height]) => ({ id,name,col,petals,rings,height,cat:'flower',pts:26 }));
  const cache = new Map();
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.72 });
  const sphere = new THREE.SphereGeometry(1, 12, 8);
  const detail = new THREE.SphereGeometry(1, 7, 5);
  const stem = new THREE.CylinderGeometry(0.72, 1, 1, 6);
  const up = new THREE.Vector3(0, 1, 0);
  const green = 0x347d40, young = 0x6a9b49;

  function buildCrop(crop) {
    const positions = [], normals = [], colors = [], indices = [];
    const position = new THREE.Vector3(), normal = new THREE.Vector3();
    const matrix = new THREE.Matrix4(), normalMatrix = new THREE.Matrix3();
    const point = new THREE.Vector3(), scale = new THREE.Vector3();
    const rotation = new THREE.Quaternion(), angles = new THREE.Euler();
    const tint = new THREE.Color();
    function stamp(source, at, axes, color, orient) {
      matrix.compose(point.fromArray(at), orient, scale.fromArray(axes));
      normalMatrix.getNormalMatrix(matrix);
      tint.setHex(color);
      const {position: p, normal: n} = source.attributes;
      const vertexOffset = positions.length / 3;
      for (const index of source.index.array) indices.push(vertexOffset + index);
      for (let i=0; i<p.count; i++) {
        position.fromBufferAttribute(p,i).applyMatrix4(matrix);
        normal.fromBufferAttribute(n,i).applyMatrix3(normalMatrix).normalize();
        positions.push(position.x,position.y,position.z);
        normals.push(normal.x,normal.y,normal.z);
        colors.push(tint.r,tint.g,tint.b);
      }
    }
    function oval(at, axes, color, tilt = [0,0,0], source = sphere) {
      angles.set(...tilt);
      stamp(source, at, axes, color, rotation.setFromEuler(angles));
    }
    function stalk(a,b,radius,color=green) {
      const from = new THREE.Vector3(...a), to = new THREE.Vector3(...b);
      const direction = to.clone().sub(from);
      const length = direction.length();
      stamp(stem, from.lerp(to,0.5).toArray(), [radius,length,radius], color,
        rotation.setFromUnitVectors(up,direction.normalize()));
    }
    function foliage(x,y,z,count=5,radius=.15,palette=[green, young]) {
      for (let i=0;i<count;i++) {
        const angle=i*2.399;
        const at=[x+Math.sin(angle)*radius*.53,y+i*.012,z+Math.cos(angle)*radius*.53];
        oval(at,[radius*.39,.027,radius],palette[i%palette.length],[.35,angle,0]);
        oval([at[0],at[1]+.022,at[2]],[radius*.042,.009,radius*.75],young,[.35,angle,0],detail);
      }
    }
    function bloom(x,y,z) {
      for (let ring=0;ring<crop.rings;ring++) {
        const size=.12-ring*.021;
        for (let i=0;i<crop.petals;i++) {
          const angle=2*Math.PI*(i+ring*.5)/crop.petals;
          const color=crop.id==='pansy' && i>2 ? 0xf5bf47 : crop.col;
          oval([x+Math.sin(angle)*size*.53,y+ring*.022,z+Math.cos(angle)*size*.53],
            [size*.48,.025,size],color,[crop.id==='snowdrop'?-.90:.32,angle,0],detail);
        }
      }
      const trumpet=crop.id==='daffodil'||crop.id==='tulip';
      oval([x,y+.036,z],[.035,trumpet?.076:.023,.034],
        crop.id==='daffodil'?0xed962b:0xf6cd63,[0,0,0],detail);
    }
    function flower(x,z,offset) {
      const y=.24+crop.height+offset;
      const yy=crop.id==='snowdrop'?y-.06:y;
      stalk([x,.24,z],[x+.025,y,z+.027],.018);
      foliage(x,.40,z,3,.13);
      if (crop.id==='hyacinth') {
        for (let i=0;i<7;i++) bloom(x+Math.sin(i*2.4)*.064,yy-i*.040,z+Math.cos(i*2.4)*.064);
      } else bloom(x+.025,yy,z+.027);
    }
    function specimen(x,z,idx) {
      const c=crop.col;
      if (crop.cat==='flower') { flower(x,z,idx*.035); return; }
      switch(crop.id) {
        case 'carrot': case 'radish': case 'potato': case 'onion': {
          const pointy=crop.id==='carrot'||crop.id==='radish';
          oval([x,.30,z],[pointy?.073:.117,pointy?.170:.092,.082],c,[.24,0,.15]);
          if (crop.id==='potato') {
            for(let k=0;k<4;k++) oval([x+.085*Math.cos(k*2.4),.36,z+.072*Math.sin(k*2.4)],[.017,.009,.015],0x9e591c,[0,0,0],detail);
          } else {
            for(let k=0;k<3;k++) oval([x,.335+k*.037,z+.080-k*.005],[.049,.005,.008],pointy?0xc88b51:0xe4a9ed,[0,0,0],detail);
          }
          foliage(x,.46,z,6,.205);
          break;
        }
        case 'cabbage': case 'broccoli': {
          const broccoli=crop.id==='broccoli';
          stalk([x,.24,z],[x,broccoli?.52:.37,z],.058);
          foliage(x,.29,z,7,.23);
          for(let k=0;k<3;k++) {
            const angle=k*2.4;
            if (broccoli) {
              for(let j=0;j<4;j++) oval([x+Math.sin(angle+j*.65)*.125,.52+(j%3)*.04,z+Math.cos(angle+j*.65)*.125],
                [.076,.073,.078],j%2?c:0x277442,[0,0,0],detail);
            } else foliage(x,.36+k*.06,z,6,.19-k*.036,[c,0x92b35d]);
          }
          break;
        }
        case 'corn': {
          stalk([x,.24,z],[x,.91,z],.029);
          foliage(x,.49,z,4,.23);
          oval([x+.064,.69,z],[.078,.147,.072],c,[.10,0,-.18]);
          for(let row=0;row<5;row++) for(let n=0;n<6;n++) {
            const a=n*Math.PI/3;
            oval([x+.064+Math.cos(a)*.059,.605+row*.038,z+Math.sin(a)*.060],[.020,.023,.022],row%2?0xf5cb4a:0xffdf69,[0,0,0],detail);
          }
          break;
        }
        case 'watermelon': case 'pumpkin': {
          const pumpkin=crop.id==='pumpkin';
          foliage(x,.28,z,4,.22);
          const lobes=pumpkin?9:8;
          oval([x,.44,z],[.176,.174,.172],c);
          for(let k=0;k<lobes;k++) {
            const a=k*2*Math.PI/lobes;
            oval([x+Math.sin(a)*.060,.44,z+Math.cos(a)*.061],[.066,.155,.135],
              pumpkin?(k%2?0xf68c23:c):0x3e883e,[.1,a,0]);
          }
          stalk([x,.59,z],[x+.020,.68,z+.015],.023,0x75783d);
          break;
        }
        case 'pineapple': case 'dragonfruit': {
          const pineapple=crop.id==='pineapple';
          oval([x,.47,z],[.136,.226,.138],c);
          for(let row=0;row<5;row++) for(let n=0;n<7;n++) {
            const a=(n+row*.5)*Math.PI*2/7, r=.124-.009*Math.abs(row-2);
            oval([x+Math.sin(a)*r,.33+row*.071,z+Math.cos(a)*r],[.035,.038,.018],
              pineapple?0xe0a82b:(n%2?0x62a444:0xec6998),[.49,a,0],detail);
          }
          foliage(x,.65,z,6,.18);
          break;
        }
        default: {
          const bunch = ['grape','green_grape','blueberry'].includes(crop.id);
          const vine = ['cucumber','grape','green_grape'].includes(crop.id);
          const tall = ['apple','pear','peach','orange','cherry'].includes(crop.id);
          const long = ['eggplant','cucumber','pear'].includes(crop.id);
          const height = tall ? .75 : vine ? .65 : .55;
          stalk([x,.24,z],[x,height+.13,z],.022,tall?0x715033:green);
          if(vine) stalk([x+.08,.24,z+.05],[x+.08,.93,z+.05],.011,0x836346);
          foliage(x,height-.08,z,6,.22);
          foliage(x,height+.05,z,4,.155);
          const count=bunch?12:crop.id==='cherry'?5:3;
          for(let k=0;k<count;k++) {
            const a=k*2.399, r=bunch?.068:.148, y=height-.16+(k%4)*.045;
            const fruit=[x+Math.sin(a)*r,y,z+Math.cos(a)*r];
            const size=bunch?.044:crop.id==='cherry'?.054:.085;
            oval(fruit,[size,long?size*1.67:size*.93,size*.96],c,[.21,a,.2]);
            if(crop.id==='strawberry') {
              for(let n=0;n<6;n++) oval([fruit[0]+Math.cos(n)*.073,y+.022*Math.sin(n*4),fruit[2]+Math.sin(n)*.073],
                [.008,.007,.008],0xffdea2,[0,0,0],detail);
            } else if (!bunch) stalk([fruit[0],y+.065,fruit[2]],[x,height+.07,z],.008);
          }
        }
      }
    }
    for(let i=0;i<3;i++) specimen((i-1)*.52,(i%2-.5)*.41,i);
    const geometry=new THREE.BufferGeometry();
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geometry.setAttribute('normal',new THREE.Float32BufferAttribute(normals,3));
    geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geometry.setIndex(indices);
    geometry.computeBoundingSphere();
    return geometry;
  }

  function makeGardenCrop(crop) {
    if (!cache.has(crop.id)) cache.set(crop.id,buildCrop(crop));
    return new THREE.Mesh(cache.get(crop.id),material);
  }

  Object.assign(SnowVillageFestival,{gardenFlowers:flowers,makeGardenCrop});
})();
