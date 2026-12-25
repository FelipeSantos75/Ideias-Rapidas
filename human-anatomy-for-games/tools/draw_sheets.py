import sys;sys.path.insert(0,'.')
import cairocffi as cairo
from mannequin import *; import poses
O='../images/'
def canvas(w,h):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);c=cairo.Context(s);c.set_source_rgb(1,1,1);c.paint();return s,c
def text(c,x,y,t,size=26,bold=False,col=(.15,.15,.18)):
    c.select_font_face('DejaVu Sans',0,1 if bold else 0);c.set_font_size(size);c.set_source_rgb(*col)
    e=c.text_extents(t);c.move_to(x-e[2]/2,y);c.show_text(t)
def ground(c,x0,x1,y):
    c.set_source_rgb(.8,.82,.85);c.set_line_width(2);c.move_to(x0,y);c.line_to(x1,y);c.stroke()
f=Figure(poses.wind_up())
s,c=canvas(1200,1330)
for i,(t,kw) in enumerate([('1. Gesture and tilts',{}),('2. Chest and pelvis',dict(masses=True)),('3. Joints and limbs',dict(masses=True,joints=True)),('4. Volumes',None)]):
    x,y=300+600*(i%2),640+580*(i//2);p=Pen(c,View(38,7,660,x,y),1.25)
    pass
    draw_volumes(p,f) if kw is None else draw_gesture(p,f,**kw)
    text(c,x,y+72 if i>1 else 455,t,28,True)
s.write_to_png(O+'mannequin_steps.png')
s,c=canvas(1500,860)
for i,(t,yaw) in enumerate([('From the front',38),('From the side',90),('From behind',222)]):
    x=250+500*i;draw_volumes(Pen(c,View(yaw,7,640,x,740),1.2),f);text(c,x,820,t,26,True)
s.write_to_png(O+'mannequin_angles.png')
