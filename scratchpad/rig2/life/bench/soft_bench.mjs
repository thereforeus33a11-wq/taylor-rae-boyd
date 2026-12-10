// Cost bench for STUDY_PHYSICS.md: 2.5D XPBD soft regions vs shape matching vs spring-pendulum jiggle.
// Units: mm, s. Run: node soft_bench.mjs [vertsPerRegionSide] [regions] [substeps]
const side = +(process.argv[2] || 12), regions = +(process.argv[3] || 10), SUB = +(process.argv[4] || 2);
const FRAME = 1 / 60, dt = FRAME / SUB;
function makeRegion(n, spacing) {
  const N = n * n, P = new Float32Array(N * 2), R = new Float32Array(N * 2), V = new Float32Array(N * 2),
    X0 = new Float32Array(N * 2), W = new Float32Array(N), H = new Float32Array(N), HV = new Float32Array(N), H0 = new Float32Array(N), HP = new Float32Array(N),
    A = new Float32Array(N), C = new Float32Array(N);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i; R[2*k] = P[2*k] = i * spacing; R[2*k+1] = P[2*k+1] = j * spacing; W[k] = 1; H0[k] = H[k] = 20; }
  const E = [], T = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j*n+i;
    if (i < n-1) E.push(k, k+1); if (j < n-1) E.push(k, k+n); if (i < n-1 && j < n-1) { E.push(k, k+n+1); T.push(k, k+1, k+n+1, k, k+n+1, k+n); } }
  const e = new Uint16Array(E), t = new Uint16Array(T), L = new Float32Array(e.length/2), TA = new Float32Array(t.length/3), EL = new Float32Array(e.length/2), TL = new Float32Array(t.length/3);
  for (let c = 0; c < L.length; c++) { const a = e[2*c], b = e[2*c+1]; L[c] = Math.hypot(R[2*a]-R[2*b], R[2*a+1]-R[2*b+1]); }
  for (let c = 0; c < TA.length; c++) { const a=t[3*c],b=t[3*c+1],d=t[3*c+2]; TA[c] = 0.5*((R[2*b]-R[2*a])*(R[2*d+1]-R[2*a+1])-(R[2*d]-R[2*a])*(R[2*b+1]-R[2*a+1])); }
  let vol0 = 0; for (let k = 0; k < N; k++) { A[k] = spacing*spacing; vol0 += A[k]*H0[k]; }
  return { n, N, P, R, V, X0, W, H, HV, H0, HP, A, C, e, t, L, TA, EL, TL, vol0 };
}
const regs = []; for (let r = 0; r < regions; r++) regs.push(makeRegion(side, 6));
const totalV = regs.reduce((s, r) => s + r.N, 0), totalE = regs.reduce((s, r) => s + r.L.length, 0), totalT = regs.reduce((s, r) => s + r.TA.length, 0);
const aAtt = 1 / 400, aEdge = 1 / 4000, aArea = 0, aH = 1 / 300, damp = 6; // compliances (mm/N-ish, relative)
function stepRegion(g, ax, ay, fx, fy, fr, fd) {
  const { N, P, R, V, X0, W, H, HV, H0, HP, A, e, t, L, TA, EL, TL } = g;
  const at = aAtt/(dt*dt), ae = aEdge/(dt*dt), ah = aH/(dt*dt);
  for (let k = 0; k < N; k++) { X0[2*k]=P[2*k]; X0[2*k+1]=P[2*k+1]; V[2*k]+=ax*dt; V[2*k+1]+=ay*dt; P[2*k]+=V[2*k]*dt; P[2*k+1]+=V[2*k+1]*dt; HP[k]=H[k]; H[k]+=HV[k]*dt; }
  EL.fill(0); TL.fill(0);
  // attachment to skinned rest (canon shape) — one projection, lambda reset each substep (small-steps)
  for (let k = 0; k < N; k++) { for (let d = 0; d < 2; d++) { const c = P[2*k+d]-R[2*k+d]; P[2*k+d] -= c/(1+at); } const ch = H[k]-H0[k]; H[k] -= ch/(1+ah); }
  // edges
  for (let c = 0; c < L.length; c++) { const a=e[2*c], b=e[2*c+1]; const dx=P[2*a]-P[2*b], dy=P[2*a+1]-P[2*b+1]; const len=Math.sqrt(dx*dx+dy*dy)||1e-6;
    const C=len-L[c]; const dl=(-C-ae*EL[c])/(2+ae); EL[c]+=dl; const sx=dl*dx/len, sy=dl*dy/len; P[2*a]+=sx; P[2*a+1]+=sy; P[2*b]-=sx; P[2*b+1]-=sy; }
  // triangle area (incompressible in-plane)
  for (let c = 0; c < TA.length; c++) { const a=t[3*c],b=t[3*c+1],d=t[3*c+2];
    const ax_=P[2*a],ay_=P[2*a+1],bx=P[2*b],by=P[2*b+1],dx=P[2*d],dy=P[2*d+1];
    const C=0.5*((bx-ax_)*(dy-ay_)-(dx-ax_)*(by-ay_))-TA[c];
    const gax=0.5*(by-dy), gay=0.5*(dx-bx), gbx=0.5*(dy-ay_), gby=0.5*(ax_-dx), gdx=0.5*(ay_-by), gdy=0.5*(bx-ax_);
    const s=gax*gax+gay*gay+gbx*gbx+gby*gby+gdx*gdx+gdy*gdy; if (s<1e-9) continue; const dl=-C/s;
    P[2*a]+=dl*gax; P[2*a+1]+=dl*gay; P[2*b]+=dl*gbx; P[2*b+1]+=dl*gby; P[2*d]+=dl*gdx; P[2*d+1]+=dl*gdy; }
  // depth field: finger contact (capsule tip) pushes H down; Laplacian membrane; region volume constraint
  const fr2 = fr*fr; for (let k = 0; k < N; k++) { const dx=P[2*k]-fx, dy=P[2*k+1]-fy, d2=dx*dx+dy*dy; if (d2<fr2) { const lim=H0[k]-fd*(1-d2/fr2); if (H[k]>lim) H[k]=lim; } }
  const n=g.n; for (let j=1;j<n-1;j++) for (let i=1;i<n-1;i++){ const k=j*n+i; const avg=0.25*(H[k-1]+H[k+1]+H[k-n]+H[k+n]); H[k]+=0.3*(avg-H[k]); }
  let vol=0, sa2=0; for (let k=0;k<N;k++){ vol+=A[k]*H[k]; sa2+=A[k]*A[k]; } const dlv=-(vol-g.vol0)/sa2; for (let k=0;k<N;k++) H[k]+=dlv*A[k];
  // velocities, damped relative to the skinned frame
  const f=Math.exp(-damp*dt); for (let k=0;k<N;k++){ V[2*k]=(P[2*k]-X0[2*k])/dt*f; V[2*k+1]=(P[2*k+1]-X0[2*k+1])/dt*f; HV[k]=(H[k]-HP[k])/dt*f; }
}
// shape matching (one cluster per region, 2D closed-form rotation), for comparison
function shapeMatch(g, alpha) { const { N, P, R } = g; let cx=0,cy=0,rx=0,ry=0; for (let k=0;k<N;k++){cx+=P[2*k];cy+=P[2*k+1];rx+=R[2*k];ry+=R[2*k+1];} cx/=N;cy/=N;rx/=N;ry/=N;
  let a=0,b=0; for (let k=0;k<N;k++){ const px=P[2*k]-cx,py=P[2*k+1]-cy,qx=R[2*k]-rx,qy=R[2*k+1]-ry; a+=px*qx+py*qy; b+=py*qx-px*qy; }
  const th=Math.atan2(b,a), c=Math.cos(th), s=Math.sin(th);
  for (let k=0;k<N;k++){ const qx=R[2*k]-rx,qy=R[2*k+1]-ry; const gx=cx+c*qx-s*qy, gy=cy+s*qx+c*qy; P[2*k]+=alpha*(gx-P[2*k]); P[2*k+1]+=alpha*(gy-P[2*k+1]); } }
// spring-pendulum jiggle: 2D damped spring per soft mass (what Live2D/Spine-style physics amounts to)
const NS = 40, SX = new Float64Array(NS*2), SV = new Float64Array(NS*2);
function springs(ax, ay) { for (let s=0;s<NS;s++){ const w=2*Math.PI*6, z=0.25; for (let d=0;d<2;d++){ const a=-w*w*SX[2*s+d]-2*z*w*SV[2*s+d]-(d?ay:ax); SV[2*s+d]+=a*dt; SX[2*s+d]+=SV[2*s+d]*dt; } } }
function bench(name, fn, frames) { for (let i=0;i<200;i++) fn(i); const t0=process.hrtime.bigint(); for (let i=0;i<frames;i++) fn(i); const ms=Number(process.hrtime.bigint()-t0)/1e6/frames; console.log(name.padEnd(46), (ms*1000).toFixed(1).padStart(8), 'us/frame'); return ms; }
console.log(`regions=${regions} verts=${totalV} edges=${totalE} tris=${totalT} substeps/frame=${SUB} (dt=${(dt*1000).toFixed(2)} ms)`);
bench('XPBD 2.5D (attach+edge+area+depth+contact)', (i) => { const ax=300*Math.sin(i*0.2), ay=-9810*0.0; for (let s=0;s<SUB;s++) for (const g of regs) stepRegion(g, ax, ay, 30+10*Math.sin(i*0.05), 30, 8, 12); }, 3000);
bench('shape matching 1 cluster/region', (i) => { for (let s=0;s<SUB;s++) for (const g of regs) shapeMatch(g, 0.3); }, 3000);
bench(`spring jiggle x${NS}`, (i) => { for (let s=0;s<SUB;s++) springs(300*Math.sin(i*0.2), 0); }, 20000);
let mx=0; for (const g of regs) for (let k=0;k<g.N;k++) mx=Math.max(mx, Math.abs(g.P[2*k]-g.R[2*k])); console.log('max xy offset (mm) after run', mx.toFixed(2), '(finite = stable)');
