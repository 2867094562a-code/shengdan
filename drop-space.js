/* global THREE, SnowVillageFestival */
(() => {
  'use strict';

  function makeSpaceView(scene, x, z) {
    const space = new THREE.Group();
    space.visible = false;
    scene.add(space);

    const clouds = new THREE.Group();
    clouds.visible = false;
    clouds.position.set(x, 0, z);
    scene.add(clouds);
    const cloudShape = document.createElement('canvas');
    cloudShape.width = cloudShape.height = 128;
    const brush = cloudShape.getContext('2d');
    for (const [u, v, radius] of [[42, 59, 34], [69, 55, 37], [85, 69, 28], [61, 81, 32], [31, 79, 26]]) {
      const mist = brush.createRadialGradient(u, v, 0, u, v, radius);
      mist.addColorStop(0, 'rgba(204,228,255,.52)');
      mist.addColorStop(0.52, 'rgba(193,220,255,.23)');
      mist.addColorStop(1, 'rgba(174,210,250,0)');
      brush.fillStyle = mist;
      brush.fillRect(0, 0, 128, 128);
    }
    const cloudTexture = new THREE.CanvasTexture(cloudShape);
    const cloudMaterial = new THREE.MeshBasicMaterial({ map: cloudTexture, transparent: true,
      depthWrite: false, side: THREE.DoubleSide, fog: false });
    const cloudGeometry = new THREE.PlaneGeometry(1, 1);
    for (let i = 0; i < 14; i++) {
      const swirl = i * 2.399;
      const radius = 22 + 14 * (i % 6);
      const cloud = new THREE.Mesh(cloudGeometry, cloudMaterial);
      cloud.position.set(Math.cos(swirl) * radius, 96 + (i % 3) * 66 + 6 * Math.sin(swirl), Math.sin(swirl) * radius);
      cloud.rotation.set(-Math.PI / 2, 0, swirl);
      cloud.scale.set(68 + (i % 5) * 8, 52 + (i % 7) * 7, 1);
      clouds.add(cloud);
    }
    const sky = new THREE.Mesh(new THREE.SphereGeometry(440, 20, 12), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, transparent: true,
      uniforms: { alpha: { value: 0 } },
      vertexShader: `
        varying vec3 direction;
        void main(){
          direction = normalize(position);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }`,
      fragmentShader: `
        varying vec3 direction;
        uniform float alpha;
        void main(){
          vec3 d = normalize(direction);
          float band = pow(1.0-abs(dot(d,normalize(vec3(0.24,0.67,0.46)))),9.0);
          vec3 ink = vec3(0.014,0.019,0.060) + band * vec3(0.051,0.042,0.086);
          gl_FragColor = vec4(ink,alpha);
        }`
    }));
    sky.renderOrder = -9;
    space.add(sky);

    // Fixed directions keep the star field still as the rider turns.
    const positions = [];
    const colors = [];
    const color = new THREE.Color();
    const count = 920;
    for (let i = 0; i < count; i++) {
      const y = 1 - 2 * (i + 0.5) / count;
      const angle = i * 2.399963;
      const r = Math.sqrt(1 - y * y);
      const size = 423 - i % 11;
      positions.push(Math.cos(angle) * r * size, y * size, Math.sin(angle) * r * size);
      color.setHex(i % 7 === 0 ? 0xffdbad : i % 4 === 0 ? 0xaeceff : 0xeef4ff);
      color.multiplyScalar(0.48 + (i % 13) * 0.038);
      colors.push(color.r, color.g, color.b);
    }
    const points = new THREE.BufferGeometry();
    points.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    points.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
    const starMaterial = new THREE.PointsMaterial({ size: 1.13, vertexColors: true, transparent: true, fog: false, depthWrite: false });
    const stars = new THREE.Points(points, starMaterial);
    stars.renderOrder = -8;
    space.add(stars);

    const planetMat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { alpha: { value: 0 } },
      vertexShader: `
        varying vec3 normalView;
        varying vec3 origin;
        void main(){
          origin = normalize(position);
          normalView = normalize(normalMatrix*normal);
          gl_Position=projectionMatrix*modelViewMatrix*vec4(position, 1.0);
        }`,
      fragmentShader: `
        varying vec3 normalView;
        varying vec3 origin;
        uniform float alpha;
        void main(){
          vec3 p = normalize(origin);
          float face = max(0.0, normalize(normalView).z);
          float rim = pow(1.0-face,3.1);
          float sun=max(0.0,dot(p,normalize(vec3(-0.4,1.0,0.36))));
          float island = sin(7.0*p.x+3.6*p.z)*cos(9.0*p.z-3.0*p.y)
            + 0.38*sin(p.x*21.0-p.z*17.0) + 0.22*sin(p.z*37.0+p.x*29.0);
          float cloud=sin(p.x*12.0-p.z*16.0+1.4*sin(p.z*11.0))+
            0.4*sin(p.x*27.0+p.z*21.0)+0.17*sin(61.0*p.z);
          vec3 water=mix(vec3(0.018,0.080,0.21),vec3(0.03,0.37,0.52),sun);
          vec3 land=mix(vec3(0.045,0.25,0.29),vec3(0.24,0.57,0.48),sun);
          vec3 base=mix(water,land,smoothstep(0.27,0.63,island));
          base=mix(base,vec3(0.66,0.83,0.89)*sun+vec3(0.06,0.11,0.2),smoothstep(0.58,1.21,cloud)*0.72);
          base=mix(base,vec3(0.20,0.66,1.0),rim*0.86);
          gl_FragColor=vec4(base,alpha);
        }`
    });
    const planet = new THREE.Mesh(new THREE.SphereGeometry(197, 34, 19), planetMat);
    planet.position.set(0, -220, 0);
    planet.renderOrder = -7;
    space.add(planet);
    const unit = THREE.MathUtils.smoothstep;
    return function update(view, altitude, active) {
      clouds.visible = active && altitude > 44 && altitude < 381;
      if (clouds.visible) cloudMaterial.opacity = unit(altitude, 44, 83) * (1 - unit(altitude, 276, 381));
      space.visible = active && altitude > 154;
      if (!space.visible) return;
      space.position.copy(view.position);
      sky.material.uniforms.alpha.value = unit(altitude, 154, 470);
      starMaterial.opacity = unit(altitude, 212, 570);
      planetMat.uniforms.alpha.value = unit(altitude, 360, 680);
    };
  }

  SnowVillageFestival.makeSpaceView = makeSpaceView;
})();
