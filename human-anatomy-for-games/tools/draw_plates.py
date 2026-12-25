import sys;sys.path.insert(0,'.')
import cairocffi as cairo, math
from mannequin import *; import poses, anatomy, body as B2
from check3d import check, mass_centre
O='../images/'
def canvas(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);c=cairo.Context(s);c.set_source_rgb(1,1,1);c.paint();return s,c
def text(c,x,y,t,size=26,bold=False,col=(.15,.15,.18),al='c'):
    c.select_font_face('DejaVu Sans',0,1 if bold else 0);c.set_font_size(size);c.set_source_rgb(*col)
    w=c.text_extents(t)[4];c.move_to(x-(w/2 if al=='c' else w if al=='r' else 0),y);c.show_text(t)
def ln(c,x0,y0,x1,y1,col=(.8,.82,.85),w=2,dash=None):
    c.set_dash(dash or []);c.set_source_rgb(*col);c.set_line_width(w);c.move_to(x0,y0);c.line_to(x1,y1);c.stroke();c.set_dash([])
ground=lambda c,a,b,y: ln(c,a,y,b,y)
BLUE=(.13,.42,.80);RED=(.80,.24,.20);G=(.42,.45,.50)
# ---------- muscles
b=poses.standing();f=Figure(b)
s,c=canvas(1500,1290);S=1130
for i,(t,yaw) in enumerate((('Front',0),('Back',180))):
    x=(522,1000)[i];g=1190;v=View(yaw,0,S,x,g);p=Pen(c,v,1.0);A=anatomy.Painter();draw_volumes(p,f,A)
    text(c,x,1262,t,32,True)
    # labels on the outer side
    want=[(n,q) for (n,sd),q in A.found.items() if sd=='R']
    skip={0:{'Latissimus dorsi','Trapezius','Gluteus medius','Soleus','Triceps','Forearm extensors','Hamstrings','Gastrocnemius'},1:{'External oblique','Serratus anterior','Vastus lateralis','Deltoid','Brachialis','Brachioradialis','Tibialis anterior','Gluteus medius','Sartorius','Adductors'}}[i]
    want=[(n,(q[0],q[1]-4,q[2]+52) if n=='Adductors' else q) for n,q in want]
    want=sorted([w for w in want if w[0] not in skip],key=lambda w:w[1][2])
    ys=[];y=110
    for n,q in want: y=max(y,q[2]);ys.append(y);y+=50
    over=max(0,ys[-1]-1150) if ys else 0
    ys=[k-over*(j/len(ys)) for j,k in enumerate(ys)]
    for (n,q),yy in zip(want,ys):
        X=262 if i==0 else 1238
        ln(c,X+(8 if i==0 else -8),yy-7,q[1],q[2],G,1.6); c.arc(q[1],q[2],3.6,0,7);c.set_source_rgb(*G);c.fill()
        text(c,X,yy,n,24,False,al='r' if i==0 else 'l')
s.write_to_png(O+'plate_muscles.png')
# ---------- proportions
s,c=canvas(1500,1330);S=1090;g=1210
rowsY=lambda y:g-y*S
crown=(b.H+b.Rh@V(0,.066,0))[1];chin=(b.H+b.Rh@V(0,-.066,0))[1];hd=crown-chin
for k in range(0,8):
    y=rowsY(crown-hd*k); ln(c,130,y,1040,y,(.72,.80,.92),1.6,[8,6]); text(c,100,y+9,str(k),26,True,BLUE)
ln(c,130,g,1040,g,(.6,.62,.66),2.4)
for x,yaw in((430,0),(850,90)): draw_volumes(Pen(c,View(yaw,0,S,x,g),1.0),f)
text(c,430,1285,'Front',30,True);text(c,850,1285,'Side',30,True)
mk=[('Eyes: half the head',b.H[1]),('Chin',chin),('Shoulder joint',b.arm['L']['shoulder'][1]),('Chest line',(b.W+b.Rc@V(0,.105,0))[1]),('Elbow',b.arm['L']['elbow'][1]),('Waist',b.W[1]),('Hip joint',b.P[1]),('Wrist',b.arm['L']['wrist'][1]),('Crotch',b.P[1]-.058),('Knee joint',b.leg['L']['knee'][1]),('Ankle',b.leg['L']['ankle'][1])]
mk.sort(key=lambda q:-q[1]);yy=0
for n,h in mk:
    y=rowsY(h);yy=max(y+8,yy+40);ln(c,1010,y,1062,yy-8,G,1.5);text(c,1070,yy,n,24,al='l');text(c,1475,yy,f'{h/crown*100:.0f}%',24,True,al='r')
s.write_to_png(O+'plate_proportions.png');print('heads tall',round(crown/hd,2),'crown',round(crown,3))
# ---------- joint range
s,c=canvas(1500,2290)
def ghost(p,loft,col=BLUE):
    for q in getattr(loft.outline(p.v),'geoms',[loft.outline(p.v)]):
        p.path(list(q.exterior.coords),True);c.set_source_rgba(*col,.10);c.fill_preserve();c.set_source_rgba(*col,.75);c.set_line_width(2);c.stroke()
def arc(p,at,r,a0,a1,lab,side=1,col=BLUE,off=1.22):
    (x,y),=p.v(at)[0];R=r*p.v.s;c.set_source_rgb(*col);c.set_line_width(3.2);c.new_path()
    A=np.linspace(a0,a1,50)
    for i,a in enumerate(A):
        q=(x+R*math.sin(math.radians(a))*side,y+R*math.cos(math.radians(a)));(c.line_to if i else c.move_to)(*q)
    c.stroke();m=(a0+a1)/2;text(c,x+R*off*math.sin(math.radians(m))*side,y+R*off*math.cos(math.radians(m))+9,lab,26,True,col)
side_leg=lambda th,kn:(np.array([0,-math.cos(math.radians(th)),math.sin(math.radians(th))]),np.array([0,-math.cos(math.radians(th-kn)),math.sin(math.radians(th-kn))]))
S=560
# 1 shoulder, side
x,g=350,690;p=Pen(c,View(90,0,S,x,g),1.0);n0=poses.standing(3);draw_volumes(p,Figure(n0));sh=n0.arm['R']['shoulder']
for a in(170,-60):
    d=np.array([0,-math.cos(math.radians(a)),math.sin(math.radians(a))]);e=sh+d*.160;w=e+d*.153;ghost(p,limb(sh,e,V(0,0,1)if a<90 else V(0,0,-1),UARM_P));ghost(p,limb(e,w,V(0,0,1)if a<90 else V(0,0,-1),FARM_P))
arc(p,sh,.235,4,170,'170');arc(p,sh,.235,-4,-60,'60',col=RED);text(c,x,745,'Shoulder: far forward, little back',26,True)
# 2 hip and knee, side
x=1130;p=Pen(c,View(90,0,S,x,g),1.0);draw_volumes(p,Figure(n0));hp=n0.leg['R']['hip']
for th,kn in((130,140),(-18,0)):
    a1,a2=side_leg(th,kn);k=hp+a1*.227;an=k+a2*.249;fr=np.cross(np.array([-1,0,0]),a1);ghost(p,limb(hp,k,fr,THIGH_P,-1));ghost(p,limb(k,an,fr if kn==0 else unit(k-(hp+an)/2),SHANK_P,-1))
arc(p,hp,.30,4,130,'132');arc(p,hp,.30,-3,-18,'18',col=RED,off=1.36)
k=hp+side_leg(130,140)[0]*.227;(kx,ky),=p.v(k)[0];text(c,kx+60,ky-4,'knee 140',26,True,BLUE,'l');text(c,x,745,'Hip and knee',26,True)
# 3 arm raise with collarbone
g=1500
for i,a in enumerate((14,95,165)):
    x=250+500*i;p=Pen(c,View(0,0,520,x,g),1.0);q=poses.standing(a);draw_volumes(p,Figure(q),anatomy.Painter(.55))
    text(c,x,g+48,f"Arm {q.arm['L']['raised']:.0f}°, collarbone +{q.arm['L']['clavicle']:.0f}°",25,True)
# 4 trunk
from poses import rot,Body
g=2200
for i,(yaw,yc,pc,lab) in enumerate(((0,0,0,'Neutral'),(0,-60,0,'Trunk twist 60°'),(90,0,60,'Forward bend 60°'))):
    x=250+500*i;q=poses.standing();L={k:dict(ankle=tuple(q.leg[k]['ankle']),pole=(.1 if k=='L' else -.1,0,1),foot=q.leg[k]['foot']) for k in'LR'}
    R=rot(yc,pc);am={k:dict(upper=tuple(rot(yc)@V(.20*z,-1,.05)),fore=tuple(rot(yc)@V(.24*z,-1,.12)),palm=(0,0,1)) for k,z in(('L',1),('R',-1))}
    q=Body((0,q.P[1],-.045 if pc else 0),rot(0,10 if pc else 0),rot(yc,pc),rot(yc*.3,pc*.45),L,am);k=check(q);print(lab,k['outside_range'],k['balanced'],round(k['angles']['trunk bend']),round(k['angles']['trunk twist']))
    draw_volumes(Pen(c,View(yaw,0,520,x,g),1.0),Figure(q),anatomy.Painter(.55));text(c,x,g+48,lab,25,True)
s.write_to_png(O+'plate_joints.png')
# ---------- punch
s,c=canvas(1500,1560)
for i,(n,q) in enumerate(poses.punch()):
    r=check(q);x=350+(780 if i%2 else 0);g=640+770*(i//2);v=View(72,5,640,x,g);p=Pen(c,v,1.0)
    A=r['angles'];print(n,{k:round(a) for k,a in A.items()},r['outside_range'],r['balanced'],'low',round(r['lowest'],3))
    draw_volumes(p,Figure(q),anatomy.Painter(.62));m=r['mass'];(mx,my),=v(m)[0];(fx,fy),=v(V(m[0],0,m[2]))[0]
    ln(c,mx,my,fx,fy,RED,2.6,[9,6]);c.arc(mx,my,8,0,7);c.set_source_rgb(*RED);c.fill();c.arc(fx,fy,5,0,7);c.fill()
    Y=lambda R:math.degrees(math.atan2(R[0,2],R[2,2]))
    text(c,x,g+58,f'{i+1}. {n}',30,True);text(c,x,g+92,f'hips {Y(q.Rp):+.0f}°   chest {Y(q.Rc):+.0f}°   elbow {A["elbow R"]:.0f}°',24,False,G)
s.write_to_png(O+'plate_punch.png')
# ---------- cycles, with the check of chapter 02
for n in('walk','run'):
    s,c=canvas(1500,1500)
    for r,(lab,yaw) in enumerate((('side',90),('three-quarter',52))):
        for i in range(4):
            b,name=poses.cycle(n,i);(r==0 and print(n,name,check(b)['outside_range']));x=190+375*i;y=660+740*r;ground(c,x-185,x+185,y+8)
            draw_volumes(Pen(c,View(yaw,6,590,x,y),1.05),Figure(b),anatomy.Painter(.62) if r else None);text(c,x,y+56,f'{i+1}. {name}',24,True)
    s.write_to_png(O+f'mannequin_{n}.png')
