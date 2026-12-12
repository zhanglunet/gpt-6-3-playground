from PIL import Image, ImageDraw, ImageFont
import numpy as np, json, subprocess, math, functools
W,H=1280,720
ink='#112e32';paper='#fff3d9'; gold='#ffb95f';muted='#b0ccbf'
@functools.lru_cache(None)
def font(size,ser):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+('Serif' if ser else 'Sans')+'CJK-Regular.ttc',size,index=2)
def label(im,x,y,s,size=23,c=paper,ser=False,anchor='lm',outline=0):
 ImageDraw.Draw(im).text((x,y),s,font=font(size,ser),fill=c,anchor=anchor,stroke_width=outline,stroke_fill=ink)
def base(num,title):
 a=Image.new('RGB',(W,H),ink)
 label(a,50,56,num,20,gold)
 label(a,50,116,title,41,paper,True)
 return a
def dot(a,x,y,r=12):
 d=ImageDraw.Draw(a)
 d.ellipse((x-r,y-r,x+r,y+r),outline='white',width=2)
 d.ellipse((x-5,y-5,x+5,y+5),fill='#ef5228',outline=paper)
def history():
 a=base('01    /    湖南 · 耒阳                                         北 ↑','从县城到今天的城区')
 label(a,1227,109,'◎  附小今址参照',22,paper,False,'rm')
 for i,y in enumerate([1975,1980,2020]):
  v=np.asarray(Image.open(f'maps/{y}.tif'))
  palette=np.array([[35,68,70],[64,109,104],[141,168,130],[251,191,92],[249,112,58]])
  rgb=np.stack([np.interp(v,[0,200,750,1800,4000],c) for c in palette.T],-1).astype('uint8')
  x=50+400*i
  label(a,x,197,str(y),34,gold,True)
  label(a,x+377,198,f'{v.sum()/1e6:.2f} km²',22,paper,False,'rm')
  a.paste(Image.fromarray(rgb).resize((378,300),0),(x,233))
  dot(a,x+191,383)
  ImageDraw.Draw(a).line((x+20,510,x+80,510),paper,3)
  label(a,x+88,510,'2 km',16)
 label(a,50,579,'每格建筑占地估算',20)
 for j,c in enumerate(palette):ImageDraw.Draw(a).rectangle((245+j*43,571,287+j*43,589),tuple(c))
 label(a,480,580,'0 至 4,000+ m²',19)
 label(a,1228,579,'各图右上角为图内建筑占地总量',20,muted,False,'rm')
 label(a,50,631,'每格约 83 × 93 米，无法辨认校门前的小路。',25)
 label(a,50,682,'European Commission, JRC   /   GHS-BUILT-S R2023A      ·      三期模型估算，同一范围与色标',17,muted)
 return a
def modern():
 a=base('02    /    现址街区','齐家岭上的附小')
 for y,s in [(214,'耒阳师范附属小学'),(261,'大桥路 139 号'),(380,'校方记载，附小创办于'),(420,'1961 年。'),(518,'橙色为现今校园范围。'),(559,'1979 年的校界与入口'),(600,'仍待核实。')]:
  label(a,50,y,s,25 if y<300 else 22,gold if y<300 else paper)
 b=Image.new('RGB',(854,720),'#e4e5d6'); d=ImageDraw.Draw(b)
 ways=json.load(open('maps/ways.json'))
 for k in range(4):
  for id,t,name,pts in ways:
   p=[(399+round((x-112.8489237)*99900),358-round((y-26.4155389)*110800)) for x,y in pts]
   if id==1252418129:
    if k==3:d.polygon(p,'#ed9256','#aa421f',3)
   elif t=='building':
    if k==0:d.polygon(p,'#c3cdbc')
   elif k in [1,2]:
    w=11 if t in ['primary','tertiary','secondary','trunk'] else 5
    d.line(p,'#93aba1' if k==1 else '#fffcf1',w+2 if k==1 else w,joint='curve')
 for x,y,s in [(604,234,'大桥路'),(453,209,'神农路'),(161,382,'蔡伦北路'),(343,90,'城北东路'),(616,453,'金山路'),(397,619,'五一东路'),(767,335,'群英北路')]:
  d.text((x,y),s,font=font(20,False),fill=ink,stroke_width=3,stroke_fill='#fffcef',anchor='mm')
 d.line((400,358,325,293,293,293),ink,2)
 d.rectangle((211,272,295,313),ink);label(b,253,291,'附小',22,paper,False,'mm')
 dot(b,399,358)
 label(b,800,55,'北 ↑',21,ink)
 d.rectangle((0,661,854,720),ink)
 d.line((30,690,130,690),paper,4);label(b,144,690,'100 m',17)
 label(b,830,690,'© OpenStreetMap contributors   ·   openstreetmap.org/copyright',16,muted,False,'rm')
 a.paste(b,(426,0));return a
maps=[history(),modern()]
for a,n in zip(maps,['compare','today']):a.save('maps/'+n+'.png')
path,cl,be=[Image.open('art/'+n+'.png').convert('RGB') for n in ['path','class','bell']]
def half(a,i):return a.crop((0,i*627+3,1254,i*627+624))
shots=[path,*maps,half(cl,0),half(cl,1),half(be,0),half(be,1),path]
times=[0,7,16,24,30,36,41,47,52]
fade=Image.fromarray(np.broadcast_to(np.clip((np.arange(H)-355)*.60,0,206).astype('uint8')[:,None],(H,W)))
black=Image.new('RGB',(W,H),'#061516')
def frame(i,u):
 src=shots[i]
 if i in [1,2]:
  a=src.copy()
  if i==1:
   x=50+400*min(2,int(u*3));ImageDraw.Draw(a).line((x,542,x+378,542),gold,3)
  else:dot(a,825,358,14+int(9*(1+math.sin(u*16))))
  return a
 z=1+.085*(u if i in (0,3,5,7) else 1-u)
 w=min(src.width,src.height*16/9)/z;h=w*9/16
 x=(src.width-w)*(.4+.2*u);y=(src.height-h)*.45
 a=src.resize((W,H),Image.Resampling.BICUBIC,box=(x,y,x+w,y+h))
 a=Image.composite(black,a,fade)
 ImageDraw.Draw(a).rectangle((1073,36,1231,79),ink)
 label(a,1152,56,'AI 情景推想',20,paper,False,'mm')
 if i==0:
  label(a,66,510,'1979     /     湖南 · 耒阳',25,gold)
  label(a,62,583,'通往附小的小路',63,paper,True)
  label(a,67,661,'耒阳师范附属小学',24)
 if i==3:label(a,64,625,'一堂算术课',39,paper,True)
 if i==5:label(a,64,625,'放学铃响了',39,paper,True)
 if i==7:
  a=Image.blend(a,black,.47)
  label(a,640,341,'“就是有一条小路，通往校门。”',45,paper,True,'mm')
  label(a,640,434,'口述记忆    /    耒阳 · 1979',22,gold,False,'mm')
 return a
proc=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -i track.wav -c:v libx264 -threads 5 -preset fast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart release/leiyang.mp4'.split(),stdin=subprocess.PIPE)
prev=black
for i,(start,end) in enumerate(zip(times,times[1:])):
 for j in range((end-start)*24):
  a=frame(i,j/((end-start)*24))
  if j<14:a=Image.blend(prev,a,j/14)
  if i==7 and j>94:a=Image.blend(a,black,(j-94)/25)
  proc.stdin.write(a.tobytes())
 prev=a
proc.stdin.close()
assert proc.wait()==0
