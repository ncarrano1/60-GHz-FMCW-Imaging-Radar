"""Handheld housing for the 60 GHz imaging radar, built with signed distance fields and meshed to STL.
Coordinates: right-handed, x along the board (0..108, user end at x=108), y across (0..60.88), z up from the sliding
surface toward the display. KiCad's board y points the other way (top view, y down), so y = 60.88 - y_board."""
import numpy as np, struct, sys, json, zipfile, io
from skimage import measure
RES=float(sys.argv[2]) if len(sys.argv)>2 else 0.3
OUT=sys.argv[1]
# ---------------- dimensions (mm) ----------------
PCB=dict(x0=0,x1=108.0,y0=0,y1=60.88,zb=11.4,zt=13.0)        # main board, raised over the two sensor breakouts
# PMW3360 breakouts (randware.us, 23.5 x 33 mm, 1.6 mm): PCB bottom 5.80 above the surface (PMW3360 datasheet Fig 4, p.6),
# so the lens flange sits 2.40 above it. Long side along x. Centres in housing coordinates (board y 29.44).
BRK=dict(lx=33.0,ly=23.5,zb=5.8,zt=7.4,clr=0.5)                # 33 x 23.5 from the seller's listing; 0.5 mm play all round
BRKS=[(20.0,31.44),(88.0,31.44)]
# Lens centre relative to the breakout centre. Not published, so assumed centred; LENS_MARGIN leaves room for that.
LENS_DX,LENS_DY=0.0,0.0
LENS_MARGIN=2.0                                                 # extra room around the lens flange and aperture
DZ=PCB['zb']-5.8                                                # how far the main board rose for the breakouts
DISP_ZB=PCB['zt']+8.5+2.54                                      # 8.5 mm socket + 2.54 mm header body -> module PCB bottom
DISP_ZT=DISP_ZB+6.45                                            # module thickness without header (docs/display.md)
FLOOR_ZB,FLOOR_ZT=0.6,2.9                                       # base plate: lens sits 2.40 above the surface (p.10), PCB gap 2.90 (p.6)
LENS_Z=2.40
WALL=2.2; CLR=0.4
X0,X1=PCB['x0']-CLR-WALL,PCB['x1']+CLR+WALL
Y0,Y1=PCB['y0']-CLR-WALL,PCB['y1']+CLR+WALL
SPLIT_Z=DISP_ZB-0.44                                            # base / bezel parting line just under the display PCB
TOP_Z=DISP_ZT+1.5
HOLES=[(3.0,3.0),(105.0,3.0),(3.0,57.88),(105.0,57.88)]
LENSES=[(bx+LENS_DX,by+LENS_DY) for bx,by in BRKS]
RADAR=(54.0,30.44)
def BY(yb): return PCB['y1']-yb                                 # board (KiCad) y -> housing y
# user-end parts, bottom side, from hardware/kicad/fmcw_radar.kicad_pcb (board coordinates)
USB_YB=47.50      # J1 USB-C (HRO TYPE-C-31-M-12): shell front 0.4 mm inside the board edge, body 3.16 mm below the PCB
SW_YB=12.50       # SW1 slide switch (MSK12C02): actuator tip 0.3 mm past the board edge, travel along y
UY,SY=BY(USB_YB),BY(SW_YB)
UZ=PCB['zb']-3.16/2                                             # USB-C centre line
json.dump(dict(DISP_ZB=DISP_ZB,DISP_ZT=DISP_ZT,SPLIT_Z=SPLIT_Z,TOP_Z=TOP_Z,X0=X0,X1=X1,Y0=Y0,Y1=Y1),open(OUT+'_dims.json','w'),indent=1)
# ---------------- grid ----------------
def grid(xr,yr,zr):
    xs=np.arange(xr[0],xr[1]+RES,RES); ys=np.arange(yr[0],yr[1]+RES,RES); zs=np.arange(zr[0],zr[1]+RES,RES)
    X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij'); return xs,ys,zs,X.astype(np.float32),Y.astype(np.float32),Z.astype(np.float32)
# ---------------- SDF primitives ----------------
def rrect2(X,Y,x0,x1,y0,y1,r):
    cx,cy=(x0+x1)/2,(y0+y1)/2; hx,hy=(x1-x0)/2-r,(y1-y0)/2-r
    qx=np.abs(X-cx)-hx; qy=np.abs(Y-cy)-hy
    return np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2)+np.minimum(np.maximum(qx,qy),0)-r
def extrude(d2,Z,z0,z1):
    dz=np.maximum(z0-Z,Z-z1)
    return np.sqrt(np.maximum(d2,0)**2+np.maximum(dz,0)**2)+np.minimum(np.maximum(d2,dz),0)
def rbox(X,Y,Z,x0,x1,y0,y1,z0,z1,r,rz=0.0):
    """box with vertical-edge radius r and edge rounding rz on top/bottom"""
    d2=rrect2(X,Y,x0+rz,x1-rz,y0+rz,y1-rz,max(r-rz,0.01))
    dz=np.maximum((z0+rz)-Z,Z-(z1-rz))
    return np.sqrt(np.maximum(d2,0)**2+np.maximum(dz,0)**2)+np.minimum(np.maximum(d2,dz),0)-rz
def cyl(X,Y,Z,cx,cy,r,z0,z1):
    return extrude(np.sqrt((X-cx)**2+(Y-cy)**2)-r,Z,z0,z1)
def cone(X,Y,Z,cx,cy,r0,r1,z0,z1):
    t=np.clip((Z-z0)/(z1-z0),0,1); r=r0+(r1-r0)*t
    return extrude(np.sqrt((X-cx)**2+(Y-cy)**2)-r,Z,z0,z1)
def U(a,b): return np.minimum(a,b)
def D(a,b): return np.maximum(a,-b)
def I(a,b): return np.maximum(a,b)
def smin(a,b,k):
    h=np.clip(0.5+0.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
# ---------------- mesh output ----------------
def write_stl(d,xs,ys,zs,name):
    v,f,_,_=measure.marching_cubes(d,0.0,spacing=(RES,RES,RES))
    v+=np.array([xs[0],ys[0],zs[0]])
    tri=v[f]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    with open(name,'wb') as fh:
        fh.write(b'60GHz radar housing'.ljust(80,b' ')); fh.write(struct.pack('<I',len(f)))
        rec=np.zeros(len(f),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); rec['n']=n; rec['v']=tri; fh.write(rec.tobytes())
    print(name,len(f),'triangles')
    write_3mf(v,f,name.replace('.stl','.3mf'))
    return v,f
def write_3mf(v,f,name):
    vs='\n'.join('<vertex x="%.3f" y="%.3f" z="%.3f"/>'%tuple(p) for p in v)
    ts='\n'.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f)
    model=('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
           '<resources><object id="1" type="model"><mesh><vertices>\n'+vs+'\n</vertices><triangles>\n'+ts+'\n</triangles></mesh></object></resources>'
           '<build><item objectid="1"/></build></model>')
    ct=('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels=('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
          '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('[Content_Types].xml',ct); z.writestr('_rels/.rels',rels); z.writestr('3D/3dmodel.model',model)
# ============ BASE (bottom shell = PixArt base plate) ============
xs,ys,zs,X,Y,Z=grid((X0-1,X1+1),(Y0-1,Y1+1),(-0.5,SPLIT_Z+0.5))
base=rbox(X,Y,Z,X0,X1,Y0,Y1,FLOOR_ZB,SPLIT_Z,5.0,1.2)
cav=rrect2(X,Y,PCB['x0']-CLR,PCB['x1']+CLR,PCB['y0']-CLR,PCB['y1']+CLR,2.4)
base=D(base,extrude(cav,Z,FLOOR_ZT,SPLIT_Z+1))
# feet: ring around each lens aperture (PixArt "surrounding mouse feet") and four pads
for lx,ly in LENSES:
    ring=np.maximum(np.sqrt((X-lx)**2+(Y-ly)**2)-8.5,6.0-np.sqrt((X-lx)**2+(Y-ly)**2))
    base=U(base,extrude(ring,Z,0.0,FLOOR_ZB+0.3))
for fx,fy in ((9,9),(99,9),(9,51.9),(99,51.9),(54,4.5),(54,56.4)):
    base=U(base,cyl(X,Y,Z,fx,fy,3.2,0.0,FLOOR_ZB+0.3))
# lens pocket (flange sits at 2.40) and optical aperture with 68.5 deg chamfer (p.10), both widened by LENS_MARGIN
m=LENS_MARGIN
for lx,ly in LENSES:
    base=D(base,extrude(rrect2(X,Y,lx-10.775-m,lx+10.775+m,ly-9.6-m,ly+9.6+m,7.05),Z,LENS_Z,FLOOR_ZT+1))
    t=np.clip((LENS_Z-Z)/(LENS_Z+0.5),0,1)
    ap=rrect2(X,Y,lx-2.6-m-t*1.8,lx+2.6+m+t*1.8,ly-2.2-m-t*1.8,ly+2.2+m+t*1.8,2.0)
    base=D(base,extrude(ap,Z,-1,LENS_Z+0.1))
# breakout seats: two ledges under the short edges hold the PCB bottom at 5.80, a wall 0.5 mm outside the outline
# locates it and stops 0.2 mm below the PCB top, and two M2 screws with DIN 9021 washers (6 mm OD) clamp it: one beside
# the middle of the short edge facing the radar, one beside the outer end of the long edge away from the header (housing
# y = by + 11.75; the header row lies along the other long edge, under J5/J6). The outer short edge has no room for a
# washer (3.9 mm to the housing wall) and sits under the display socket's pins, so it gets no screw. Each boss stays
# outside the pocket, so a washer overlaps the board edge by 1.3 mm (0.8 mm with the board pushed fully away).
# The breakout's own holes are not dimensioned anywhere, so they are not used.
hx_,hy_=BRK['lx']/2,BRK['ly']/2; c=BRK['clr']
for bx,by in BRKS:
    wall=D(rrect2(X,Y,bx-hx_-c-1.2,bx+hx_+c+1.2,by-hy_-c-1.2,by+hy_+c+1.2,2.0),rrect2(X,Y,bx-hx_-c,bx+hx_+c,by-hy_-c,by+hy_+c,1.0))
    base=U(base,extrude(wall,Z,FLOOR_ZT-0.1,BRK['zt']-0.2))
    pocket=rrect2(X,Y,bx-hx_-c,bx+hx_+c,by-hy_-c,by+hy_+c,1.0)
    for sx in (-1,1):
        lx0,lx1=sorted((bx+sx*(hx_-3.2),bx+sx*(hx_+c)))        # ledge from 3.2 mm inside the outline out to the wall,
        ledge=rrect2(X,Y,lx0,lx1,by-hy_+1.0,by+hy_+c,0.5)       # and out to the wall on the free long edge
        base=U(base,extrude(ledge,Z,FLOOR_ZT-0.1,BRK['zb']))
    inner=1 if bx<RADAR[0] else -1                              # +1: the radar is toward +x
    for cx_,cy_ in ((bx+inner*(hx_+c+1.2),by),(bx-inner*(hx_-3.0),by+hy_+c+1.2)):
        base=U(base,D(cyl(X,Y,Z,cx_,cy_,2.7,FLOOR_ZT-0.1,BRK['zt']),extrude(pocket,Z,FLOOR_ZT-1,BRK['zt']+1)))
        base=D(base,cyl(X,Y,Z,cx_,cy_,0.8,BRK['zb']-2.6,BRK['zt']+1))      # M2 self-tapping pilot
# radar window: antennas radiate down from the top of the package (BGT60TR13C Fig 80, p.108); chamfered 45 deg
rx,ry=RADAR
t=np.clip((FLOOR_ZT-Z)/(FLOOR_ZT+0.5),0,1)
base=D(base,extrude(rrect2(X,Y,rx-7-t*3,rx+7+t*3,ry-7-t*3,ry+7+t*3,2.0),Z,-1,FLOOR_ZT+0.1))
# screw bosses up to the PCB, M3 clearance + countersink from below
for hx,hy in HOLES:
    base=U(base,cyl(X,Y,Z,hx,hy,3.3,FLOOR_ZB,PCB['zb']))
    base=D(base,cyl(X,Y,Z,hx,hy,1.7,-1,PCB['zb']+1))
    base=D(base,cone(X,Y,Z,hx,hy,3.2,1.7,-1,FLOOR_ZB+1.7))
# (no floor pockets needed: the raised board keeps USB-C, the switch and the display pins above the floor)
# user-end openings.
# USB-C: the shell front is 3.0 mm inside the outer wall face, too deep for a plug to seat through a shell-sized hole.
# The opening takes the largest overmold the USB-C spec allows (12.35 x 6.5 mm) right through the wall, open at the
# bottom, so the plug seats until its overmold meets the board edge (0.4 mm from the shell).
base=D(base,extrude(rrect2(X,Y,X1-WALL-1,X1+1,UY-6.6,UY+6.6,2.0),Z,-1,UZ+3.55))
# switch: slot for the actuator travel, inside a finger scoop that leaves the actuator 1.1 mm behind the scoop floor
base=D(base,extrude(rrect2(X,Y,X1-WALL-1,X1+1,SY-4.4,SY+4.4,1.0),Z,3.1+DZ,6.2+DZ))
scoop=np.maximum((np.sqrt(((Y-SY)/7.0)**2+((Z-4.65-DZ)/3.4)**2)-1.0)*3.4,(X1-1.2)-X)
base=D(base,scoop)
# label recess on the underside
base=D(base,extrude(rrect2(X,Y,40,68,47,55,1.0),Z,FLOOR_ZB-0.1,FLOOR_ZB+0.4))
write_stl(base,xs,ys,zs,OUT+'_base.stl')
del X,Y,Z,base
# ============ BEZEL (display frame + palm hood) ============
xs,ys,zs,X,Y,Z=grid((X0-1,X1+40),(Y0-1,Y1+1),(7.5,TOP_Z+1))
bez=rbox(X,Y,Z,X0,X1,Y0,Y1,SPLIT_Z,TOP_Z,5.0,2.4)
# palm hood behind the user end: continues the bezel's top surface and slopes down under the palm.
# Open underneath so the USB plug and the power switch stay reachable.
HB=9.6                                           # lowest edge of the hood
cxh,cyh=X1-12.0,(Y0+Y1)/2
ax,ay,az=44.0,(Y1-Y0)/2,TOP_Z-HB
ell=np.sqrt(((X-cxh)/ax)**2+((Y-cyh)/ay)**2+((Z-HB)/az)**2)
hood=(ell-1.0)*min(ax,ay,az)
hood=np.maximum(hood,X1-6.0-X)
outer=smin(bez,hood,5.0)
th=2.6
ell_i=np.sqrt(((X-cxh)/(ax-th))**2+((Y-cyh)/(ay-th))**2+((Z-HB)/(az-th))**2)
inner=np.maximum((ell_i-1.0)*min(ax,ay,az),X1+0.6-X)
outer=D(outer,np.maximum(inner,HB+0.01-Z))
outer=D(outer,extrude(rrect2(X,Y,X1-1,X1+60,Y0-5,Y1+5,1),Z,-10,HB))
# finger scallops on both sides of the hood
for sy,sgn in ((Y0,-1),(Y1,1)):
    sc=np.sqrt((X-(X1+16))**2+(Y-(sy+sgn*10.0))**2)-14.5
    outer=D(outer,extrude(sc,Z,HB-1,TOP_Z+2))
# display cavity, viewing window (visible area 83.52 x 55.68, assumed centred), chamfer on top
outer=D(outer,extrude(rrect2(X,Y,PCB['x0']-CLR,PCB['x1']+CLR,PCB['y0']-CLR,PCB['y1']+CLR,2.4),Z,SPLIT_Z-1,DISP_ZT+0.15))
t=np.clip((Z-DISP_ZT)/(TOP_Z-DISP_ZT),0,1)
outer=D(outer,extrude(rrect2(X,Y,12.0-t*1.2,96.0+t*1.2,2.35-t*1.2,58.53+t*1.2,1.5),Z,DISP_ZT-1,TOP_Z+1))
# posts with M3 heat-set inserts that clamp the display PCB at its four holes
for hx,hy in HOLES:
    outer=U(outer,cyl(X,Y,Z,hx,hy,3.4,DISP_ZB+1.6,TOP_Z-0.5))
    outer=D(outer,cyl(X,Y,Z,hx,hy,2.05,DISP_ZB+1.0,DISP_ZB+1.6+6.0))
outer=D(outer,extrude(rrect2(X,Y,X0-2,X1+2,Y0-2,Y1+2,1),Z,-10,SPLIT_Z))  # nothing below the parting line inside the body
write_stl(outer,xs,ys,zs,OUT+'_bezel.stl')
del X,Y,Z,outer
# ============ SPACERS (PCB top to display PCB bottom) ============
L=DISP_ZB-PCB['zt']
xs,ys,zs,X,Y,Z=grid((-4,40),(-4,4),(-0.5,L+0.5))
sp=np.full(X.shape,1e3,dtype=np.float32)
for i in range(4): sp=U(sp,D(cyl(X,Y,Z,i*10.0,0,3.0,0,L),cyl(X,Y,Z,i*10.0,0,1.7,-1,L+1)))
write_stl(sp,xs,ys,zs,OUT+'_spacers_x4.stl')
print('spacer length %.2f mm'%L, 'display PCB bottom z=%.2f top of glass z=%.2f top of bezel z=%.2f'%(DISP_ZB,DISP_ZT,TOP_Z))
