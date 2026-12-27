"""EV-Cockpit: das 3D-Auto im Browser, gemeinsam fuer Startseite (mein_auto_seite) und Cockpit-Seite (cockpit_seiten).

- Einpassung: Die Kamera misst das Modell ueber eine ganze Drehung und rueckt so nah heran, dass es das Bild fuellt und nie
  abgeschnitten wird - bei jedem Seitenverhaeltnis der Karte.
- Licht: weiches Studio als Umgebung (hier gebaut, keine Bilddatei). Ohne Umgebung spiegelt der metallische Lack nur Schwarz.
Reines Textmodul ohne Abhaengigkeiten.
"""

# evcAuto3d(canvas, info aus /modell3d/info) -> {r, pivot, zeichne, farbe(hex), ende}
AUTO3D_JS = r"""// Gemeinsames 3D-Auto (auto3d_js.py)
async function evcAuto3d(cv,i){
 const THREE=await import('three');
 const {GLTFLoader}=await import('/static/three/examples/jsm/loaders/GLTFLoader.js');
 const {DRACOLoader}=await import('/static/three/examples/jsm/loaders/DRACOLoader.js');
 const dr=new DRACOLoader();dr.setDecoderPath('/static/three/examples/jsm/libs/draco/gltf/');const lo=new GLTFLoader();lo.setDRACOLoader(dr);
 let auto;try{auto=(await lo.loadAsync('/modell3d/datei')).scene;}finally{dr.dispose();}      // erst laden, dann WebGL anfassen
 const r=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true});r.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
 const sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(24,1,0.1,200);
 // Studio: heller Raum, helle Decke, zwei Lichtwaende, dunklerer Boden
 const st=new THREE.Scene(),wand=(f,h,x,y,z,b,hh,t)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(b,hh,t),new THREE.MeshBasicMaterial({color:new THREE.Color(f).multiplyScalar(h),side:THREE.DoubleSide}));m.position.set(x,y,z);st.add(m);};
 wand(0xffffff,0.5,0,0,0,20,12,20);wand(0xffffff,1.7,0,5.8,0,11,0.1,11);wand(0xffffff,1.5,-9.8,1.5,0,0.1,5,13);wand(0xffffff,1.5,9.8,1.5,0,0.1,5,13);wand(0xb8c4cc,0.25,0,-5.9,0,19,0.1,19);
 const pm=new THREE.PMREMGenerator(r);sc.environment=pm.fromScene(st,0.03).texture;pm.dispose();
 const dl=new THREE.DirectionalLight(0xffffff,0.7);dl.position.set(4,7,5);sc.add(dl);
 const lack=[];
 auto.traverse(o=>{if(!o.isMesh)return;const n=((o.name||'')+' '+((o.material&&o.material.name)||'')).toLowerCase();
  if(n.includes(i.paint)){o.material=o.material.clone();o.material.metalness=Math.min(o.material.metalness||0,0.15);lack.push(o.material);}});
 const box=new THREE.Box3().setFromObject(auto),mi=box.getCenter(new THREE.Vector3());auto.position.sub(mi);
 const pivot=new THREE.Group();pivot.add(auto);pivot.rotation.y=Math.PI;sc.add(pivot);   // Front der Modelle zeigt nach -Z: von vorn beginnen
 // Umriss des Autos bei jeder Drehung: je Hoehenstreifen der groesste Abstand von der Drehachse, unten und oben im Streifen
 pivot.updateMatrixWorld(true);const N=24,H=box.max.y-box.min.y||1,rad=new Array(N).fill(0),v=new THREE.Vector3();
 auto.traverse(o=>{const p=o.isMesh&&o.geometry.attributes.position;if(!p)return;
  for(let k=0;k<p.count;k++){v.fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld);
   const s=Math.max(0,Math.min(N-1,Math.floor((v.y/H+0.5)*N)));rad[s]=Math.max(rad[s],Math.hypot(v.x,v.z));}});
 const um=[];rad.forEach((q,s)=>{if(q)for(let a=0;a<48;a++)for(const e of [0,1])um.push(new THREE.Vector3(q*Math.cos(a*Math.PI/24),((s+e)/N-0.5)*H,q*Math.sin(a*Math.PI/24)));});
 const blick=new THREE.Vector3(1,0.3,1).normalize();
 const passe=()=>{const w=cv.clientWidth||320,h=cv.clientHeight||150;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();
  let d=Math.max(...rad)*5,ty=0;
  for(let k=0;k<14;k++){cam.position.copy(blick).multiplyScalar(d);cam.position.y+=ty;cam.lookAt(0,ty,0);cam.updateMatrixWorld(true);
   let x=0,u=9,o=-9;um.forEach(p=>{v.copy(p).project(cam);x=Math.max(x,Math.abs(v.x));u=Math.min(u,v.y);o=Math.max(o,v.y);});
   ty+=(u+o)/2*d*Math.tan(cam.fov*Math.PI/360);d*=Math.max(x,(o-u)/2)/0.96;}
  r.render(sc,cam);};
 passe();window.addEventListener('resize',passe);
 const farbe=hex=>lack.forEach(m=>m.color&&m.color.set(hex)),zeichne=()=>r.render(sc,cam);
 farbe(i.farbe||((i.farben||[])[0]||{}).hex||'#E8E8EC');
 r.setAnimationLoop(()=>{if(document.hidden)return;pivot.rotation.y+=0.004;zeichne();});
 const ende=()=>{window.removeEventListener('resize',passe);r.setAnimationLoop(null);r.dispose();};
 return {r:r,pivot:pivot,zeichne:zeichne,farbe:farbe,ende:ende};}
"""
