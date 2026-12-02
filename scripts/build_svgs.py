import os
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
FONT='ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'
SANS='Segoe UI,Helvetica,Arial,sans-serif'
RM='@media (prefers-reduced-motion:reduce){*{animation:none!important}}'

def header(fname,title):
    W,H=900,64
    tw=len(title)*11.2+14
    x0=36+tw+20
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<style>
.t{{font-family:{SANS};font-size:22px;font-weight:700;fill:#d4af37}}
.tr{{stroke:#c9a227;stroke-width:2;opacity:.5;fill:none}}
.sig{{fill:#fff6c8;opacity:0;animation:run 3.2s cubic-bezier(.5,0,.5,1) infinite}}
@keyframes run{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:1}}92%{{opacity:1}}100%{{transform:translateX({W-40-x0}px);opacity:0}}}}
.pad{{fill:#d4af37}}
.glow{{animation:g 3.2s ease-in-out infinite}}
@keyframes g{{0%,85%{{fill:#2a2f2c}}92%{{fill:#5cff9d}}100%{{fill:#2a2f2c}}}}
{RM}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0c2b21" stroke="#1d4a3a" stroke-width="2"/>
<rect x="16" y="15" width="8" height="34" rx="2" class="pad"/>
<text class="t" x="36" y="40">{title}</text>
<path class="tr" d="M{x0} 32 H{W-60} l12 -12 H{W-36}"/>
<circle cx="{x0}" cy="32" r="5" class="pad"/>
<circle class="sig" cx="{x0}" cy="32" r="3.2"/>
<circle class="glow" cx="{W-30}" cy="20" r="6" fill="#2a2f2c" stroke="#d4af37" stroke-width="2"/>
</svg>'''
    open(f'{A}/{fname}','w').write(s)

for f,t in [('h-working.svg',"What I'm working on"),('h-roadmap.svg','The GPU-from-scratch roadmap'),('h-stack.svg','Stack'),('h-activity.svg','Activity')]:
    header(f,t)

# roadmap
stages=["Digital logic + HDL","ALU + register file on FPGA","Single shader core + ISA","Memory controller + cache","Multi-core + warp scheduler","Matrix multiply, end to end"]
# Update your progress here, then run: python scripts/build_svgs.py
state=["now","next","next","next","next","next"]  # change to "done" / "now" / "next"
W,H=900,300
xs=[90+i*144 for i in range(6)]
yrow=[110,190,110,190,110,190]
p=f'M40 150 '
pts=list(zip(xs,yrow))
d='M40 150 L'+' L'.join(f'{x} {y}' for x,y in pts)+f' L{W-40} 150'
s=[f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GPU roadmap: {'; '.join(f'{a} ({b})' for a,b in zip(stages,state))}">
<style>
.mono{{font-family:{FONT}}}
.tr{{stroke:#c9a227;stroke-width:2.5;fill:none;opacity:.45}}
.flow{{stroke:#fff6c8;stroke-width:3;fill:none;stroke-dasharray:14 900;stroke-linecap:round;animation:f 4s linear infinite}}
@keyframes f{{from{{stroke-dashoffset:914}}to{{stroke-dashoffset:0}}}}
.done{{fill:#d4af37;stroke:#d4af37}}
.next{{fill:#17191d;stroke:#3a5c4e}}
.now{{fill:#5cff9d;stroke:#5cff9d;animation:b 1.4s ease-in-out infinite}}
.ring{{fill:none;stroke:#5cff9d;stroke-width:2;transform-box:fill-box;transform-origin:center;animation:r 1.8s ease-out infinite}}
@keyframes b{{50%{{opacity:.35}}}}
@keyframes r{{from{{transform:scale(1);opacity:.9}}to{{transform:scale(2.6);opacity:0}}}}
.lbl{{font-size:12px;fill:#e8efe9}}
.dim{{fill:#7f9a8e}}
.st{{font-size:10.5px}}
{RM}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="#0c2b21" stroke="#1d4a3a" stroke-width="2"/>''']
for gx in range(24,W,24):
    for gy in range(24,H,24):
        s.append(f'<circle cx="{gx}" cy="{gy}" r="0.9" fill="#1f5442"/>')
s.append(f'<path class="tr" d="{d}"/>')
# flow only up to current stage
cur=max([i for i,v in enumerate(state) if v in("now","done")],default=0)
d2='M40 150 L'+' L'.join(f'{x} {y}' for x,y in pts[:cur+1])
s.append(f'<path class="flow" d="{d2}" pathLength="900"/>')
s.append('<rect x="28" y="138" width="14" height="24" rx="2" fill="#d4af37"/>')
s.append(f'<rect x="{W-42}" y="138" width="14" height="24" rx="2" fill="#d4af37"/>')
lab={"done":"done","now":"in progress","next":"up next"}
for i,((x,y),name,st) in enumerate(zip(pts,stages,state)):
    if st=="now": s.append(f'<circle class="ring" cx="{x}" cy="{y}" r="10"/>')
    s.append(f'<circle class="{st}" cx="{x}" cy="{y}" r="10" stroke-width="2.5"/>')
    ty= y-26 if y<150 else y+34
    words=name.split(' + ') if ' + ' in name else [name]
    cls='lbl' if st!='next' else 'lbl dim'
    # wrap at ~20 chars
    lines=[];cur_l=''
    for w in name.split(' '):
        if len(cur_l)+len(w)+1>18 and cur_l: lines.append(cur_l);cur_l=w
        else: cur_l=(cur_l+' '+w).strip()
    lines.append(cur_l)
    if y<150: base=ty-(len(lines)-1)*15-14
    else: base=ty
    s.append(f'<text class="mono {cls} st" x="{x}" y="{base}" text-anchor="middle" fill="{"#5cff9d" if st=="now" else "#d4af37" if st=="done" else "#5f8f7b"}" style="fill:{"#5cff9d" if st=="now" else "#d4af37" if st=="done" else "#5f8f7b"}">{lab[st]}</text>')
    for k,l in enumerate(lines):
        s.append(f'<text class="mono {cls}" x="{x}" y="{base+16+k*15}" text-anchor="middle">{l}</text>')
s.append(f'<text class="mono" x="{W/2}" y="{H-16}" text-anchor="middle" font-size="11" fill="#5f8f7b">each stage gets marked done once it runs on real hardware</text>')
s.append('</svg>')
open(f'{A}/roadmap.svg','w').write('\n'.join(s))

# footer
W,H=900,90
f=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Open to collaborating with anyone working on AI systems or hardware">
<style>
.tr{{stroke:#c9a227;stroke-width:2;opacity:.45;fill:none}}
.sl{{fill:#fff6c8;opacity:0;animation:l 3s ease-in infinite}}
.sr{{fill:#fff6c8;opacity:0;animation:r 3s ease-in infinite}}
@keyframes l{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}90%{{opacity:1}}100%{{transform:translateX(220px);opacity:0}}}}
@keyframes r{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}90%{{opacity:1}}100%{{transform:translateX(-220px);opacity:0}}}}
.led{{animation:k 3s ease-in-out infinite}}
@keyframes k{{0%,85%{{fill:#2a2f2c}}95%{{fill:#5cff9d}}100%{{fill:#2a2f2c}}}}
{RM}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="#0c2b21" stroke="#1d4a3a" stroke-width="2"/>
<path class="tr" d="M30 45 H250"/><path class="tr" d="M650 45 H870"/>
<circle class="sl" cx="30" cy="45" r="3.2"/><circle class="sr" cx="870" cy="45" r="3.2"/>
<rect x="250" y="20" width="400" height="50" rx="8" fill="#17191d" stroke="#2c3036" stroke-width="2"/>
<circle class="led" cx="276" cy="45" r="5" fill="#2a2f2c" stroke="#d4af37" stroke-width="1.5"/>
<text x="462" y="50" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#e8efe9">open to collaborating on AI + hardware</text>
</svg>'''
open(f'{A}/footer.svg','w').write(f)
