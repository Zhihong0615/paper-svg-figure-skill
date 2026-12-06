"""Editable reconstruction of FCCM'26 Figure 2. Run with Python 3."""
from math import sin, cos, pi, exp
from random import Random
from pathlib import Path
import xml.etree.ElementTree as ET

PALETTE = {
    "paper": "#ffffff", "ink": "#000000", "numbers": "#808080",
    "blue": "#76ade2", "orange": "#f09f75", "surface": "#3c4dc1",
    "pale_blue": "#8dbbe7", "table": "#f4f7f0", "case": "#050608",
    "warm_white": "#fffffd", "highlight": "#f3f6ef",
}
FONTS = {"sans": "Liberation Sans", "serif": "Liberation Serif"}
LAYOUT = {
    "size": (1069, 599), "abacus_clip": (20, 26, 231, 230),
    "abacus_transform": "matrix(.316667 -.095 .096667 .313333 -9 106)",
    "cassette_transform": "translate(20 360) scale(.333333)",
    "rows": (0, 298.5), "line_numbers": (1048.05, 44.85, 33.17),
    "projections": [(703.5, 89.7, 238, "Token"), (710.5, 237.9, 226, "Channel"),
                    (703.5, 386.7, 238, "Token"), (710.5, 534.4, 226, "Channel")],
}

def elem(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})

def group(p, name, **attrs):
    return elem(p, 'g', id=name, **attrs)

def rect(p,x,y,w,h,col,**kw):
    return elem(p,'rect',x=x,y=y,width=w,height=h,fill=col,**kw)

def oval(p,x,y,rx,ry,col,**kw):
    return elem(p,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=col,**kw)

def line(p,x,y,X,Y,col,w=1,**kw):
    return elem(p,'line',x1=x,y1=y,x2=X,y2=Y,stroke=col,stroke_width=w,**kw)

def path(p,d,col='none',**kw):
    return elem(p,'path',d=d,fill=col,**kw)

def polygon(p,points,col,**kw):
    return elem(p,'polygon',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in points),fill=col,**kw)

def label(p,x,y,value,size,fill='#000000',font='sans',anchor='middle',angle=0):
    node=elem(p,'text',x=x,y=y,font_family=FONTS[font],font_size=size,
              text_anchor=anchor,fill=fill)
    if angle: node.set('transform',f'rotate({angle} {x} {y})')
    node.text=str(value)

def paint(name):
    return f'url(#{name})'

def gradient(defs,name,stops,across=False,radial=False):
    if radial:
        g=elem(defs,'radialGradient',id=name,cx='43%',cy='27%',r='74%')
    else:
        g=elem(defs,'linearGradient',id=name,x2='100%' if across else '0%',
               y2='0%' if across else '100%')
    for pos,c in stops: elem(g,'stop',offset=pos,stop_color=c)

def materials(d):
    gradient(d,'paper-shadow',[(0,'#eeefe7'),(.55,'#fafbf6'),(1,'#f0f3ec')])
    gradient(d,'lacquer',[(0,'#65564b'),(.2,'#182028'),(.36,'#050708'),(.78,'#0a0e0e'),(1,'#5c5350')])
    gradient(d,'rod',[(0,'#c4a471'),(.28,'#ecd99f'),(.6,'#faf0b9'),(1,'#b79e63')],True)
    gradient(d,'stile',[(0,'#884126'),(.22,'#c44c32'),(.58,'#e15f42'),(1,'#761e12')],True)
    gradient(d,'bead',[(0,'#786053'),(.21,'#554036'),(.42,'#29191a'),(.68,'#0d0c10'),(.9,'#17151a'),(1,'#473533')],radial=True)
    gradient(d,'red-crosspiece',[(0,'#b53f28'),(.35,'#e97959'),(.68,'#ef8a6c'),(.89,'#b44129'),(1,'#6b1e17')])
    gradient(d,'shell-glass',[(0,'#302931'),(.035,'#e9e1e4'),(.11,'#cabfc7'),(.16,'#f4f0ef'),(.49,'#e1d5de'),(.70,'#f0e7e7'),(.73,'#a68f9e'),(.79,'#e3d5de'),(1,'#796170')])
    gradient(d,'cassette-rim',[(0,'#060607'),(.13,'#594b53'),(.35,'#ddd0d6'),(.7,'#ad99a6'),(.95,'#352933'),(1,'#080709')],True)
    gradient(d,'tape-base',[(0,'#2d1e2b'),(.17,'#b19da9'),(.48,'#bfadb6'),(.56,'#654b5a'),(.69,'#d2bdc8'),(1,'#4d3d48')])
    gradient(d,'roller',[(0,'#3c2a36'),(.4,'#211720'),(.85,'#08060a'),(1,'#43333f')],radial=True)
    for name,low,high in [('cool-peak','#98adf6','#eff3fc'),('warm-peak','#9baff5','#ffdbb9'),('red-peak','#d51f2e','#f0c9ce')]:
        gradient(d,name,[(0,high),(.38,low),(1,low)])
    clip=elem(d,'clipPath',id='photo-window')
    rect(clip,*LAYOUT['abacus_clip'],'white')

# Bead centers in the rectified frame, ordered by rod and deck.
BEAD_CENTERS = (
    ((70, 87), (72, 119), (71, 233), (71, 267), (74, 299), (74, 329), (74, 360)),
    ((123, 91), (122, 121), (126, 229), (123, 262), (123, 294), (125, 326), (125, 362)),
    ((177, 91), (180, 125), (181, 234), (179, 271), (180, 303), (179, 333), (179, 364)),
    ((289, 97), (290, 127), (291, 241), (292, 273), (292, 301), (290, 333), (291, 366)),
    ((340, 94), (341, 126), (341, 238), (346, 271), (343, 303), (343, 335), (349, 366)),
    ((398, 94), (396, 125), (400, 239), (401, 269), (402, 301), (401, 334), (402, 366)),
    ((455, 96), (450, 125), (454, 240), (456, 271), (457, 304), (457, 334), (457, 367)),
    ((509, 93), (506, 124), (509, 237), (508, 268), (510, 300), (511, 333), (509, 365)),
    ((563, 91), (562, 125), (564, 240), (565, 271), (565, 301), (565, 332), (565, 364)),
    ((613, 92), (617, 123), (617, 240), (618, 271), (620, 301), (623, 333), (623, 364)),
    ((668, 93), (668, 123), (673, 185), (673, 217), (671, 300), (671, 332), (674, 362)),
    ((723, 55), (721, 123), (723, 184), (727, 214), (727, 245), (724, 332), (722, 363)),
)

def bead(g,x,y,angle):
    b=elem(g,'g',transform=f'translate({x:.2f} {y:.2f}) rotate({angle:.2f})')
    path(b,'M-22 0 Q-22 -15 -9 -16 Q2 -19 14 -15 Q23 -12 22 0 Q21 13 12 15 Q-1 19 -14 14 Q-22 11 -22 0Z',paint('bead'))
    oval(b,-1,8.8,10,4.4,'#b9a39b')
    oval(b,-1,9,6.3,2.8,'#f2e8d9')
    oval(b,2,-6.5,8.4,2.7,'#68554b',opacity=.66)

def abacus(root):
    p=group(root,'abacus-input',clip_path=paint('photo-window'))
    rect(p,*LAYOUT['abacus_clip'],paint('paper-shadow'))
    g=group(p,'counting-frame',transform=LAYOUT['abacus_transform'])
    # The shallow shear accounts for the photographed frame's perspective.
    g=elem(g,'g',transform='matrix(1 .011 -.028 1 2 0)')
    rect(g,10,6,776,407,paint('lacquer'),rx=5)
    rect(g,44,39,705,349,'#faf9f5',stroke='#8e5140',stroke_width=7)
    rect(g,13,6,772,31,paint('lacquer'),rx=4)
    for x in (192,566):
        rect(g,x,38,39,350,paint('stile'))
        rect(g,x+3,38,30,350,paint('red-crosspiece'),opacity=.80 if x<250 else .33)
    rods=group(g,'abacus-rods')
    upper=group(g,'upper-deck')
    lower=group(g,'lower-deck')
    for column in BEAD_CENTERS:
        x=column[1][0]
        rect(rods,x-5,38,11,351,paint('rod'))
        for k,(cx,cy) in enumerate(column):
            bead(upper if k<2 else lower,cx,cy,5)
    rect(g,22,145,750,26,paint('lacquer'))
    for x,w in [(22,148),(626,146)]:
        rect(g,x,146,w,23,paint('rod'),rx=5)
        for dx in (6,26,w-19,w-8): oval(g,x+dx,157,6,7,'#f2dfa4')
    rect(g,11,384,763,27,paint('lacquer'))
    rect(g,13,22,27,374,paint('cassette-rim'),opacity=.26)

def cassette(root):
    p=group(root,'cassette-input',transform=LAYOUT['cassette_transform'])
    rect(p,18,23,670,426,paint('cassette-rim'),rx=23)
    rect(p,31,32,642,407,paint('shell-glass'),rx=14,stroke='#201720',stroke_width=4)
    # Clear lip above the reels, seen edge-on with two reflected highlights.
    top=elem(p,'g',transform='matrix(1 -.007 0 1 0 4)')
    rect(top,30,23,644,13,'#171319',rx=6)
    rect(top,36,31,628,34,'#f5eff1')
    rect(top,120,34,453,5,'#a99ca5')
    rect(top,121,40,452,3,'#796a76')
    rect(top,118,44,456,17,'#faf7f1')
    for x in (111,566):
        rect(top,x,33,27,23,'none',rx=3,stroke='#766571',stroke_width=3)
    # Ribs and seams in the clear injection-moulded shell.
    for y,h,c in [(66,6,'#705e6b'),(73,3,'#b5a9b1'),(148,5,'#5c505c'),(155,3,'#afa3ab'),
                  (272,6,'#514452'),(281,2,'#fefbfa'),(327,10,'#5e4958'),(343,4,'#aa97a4')]:
        rect(p,36,y,637,h,c)
    for x in (37,665):
        rect(p,x-2,75,5,250,'#8e7987',rx=2)
        line(p,x+4,80,x+2,325,'#f4e8ec',2.6)
    for x in (41,660):
        line(p,x,71,x-3,321,'#a4919d',4)
        oval(p,x+2,136,6.5,7,'#463b46');oval(p,x,135,2,3,'#e1d5dd')
    path(p,'M38 259 Q55 112 150 90 Q232 51 304 102 M376 138 Q436 52 566 98 Q645 116 674 259',
         stroke='#342b35',stroke_width=5)
    for x in (95,112,339,357,566,583,601):
        oval(p,x,122,12,19,'none',stroke='#453a42',stroke_width=4,transform=f'rotate(24 {x} 122)')
    for x in (321,384):
        for r in (20,25,30):
            oval(p,x,97,r,r,'none',stroke='#6d5259',stroke_width=2.8)
    for x in (82,580):
        rect(p,x-14,32,43,34,'#d6ccd3',rx=4,stroke='#51424e',stroke_width=4)
        rect(p,x-6,35,28,24,'#ede7e9',rx=3)
    for x in (43,662):
        oval(p,x,49,16,17,'#241c25');oval(p,x-3,47,10,12,'#08080a')
    label(p,73,309,'A',24,'#39202b');label(p,632,309,'B',24,'#39202b')
    for x in (74,633): oval(p,x,301,12,12,'none',stroke='#46343d',stroke_width=3)
    label(p,356,309,'LOW NOISE',13,'#382c35')
    reels=group(p,'cassette-tape-and-hubs')
    for cx,cy,r in [(212,212,134),(491,215,122)]:
        oval(reels,cx,cy,r+2.4,r+1.8,'#6d6068')
        oval(reels,cx,cy,r,r*.986,'#050608')
        oval(reels,cx+1,cy+3,r-8,r-7,'#030303')
        for a,b in [(0,.85),(1.08,2.3),(2.55,3.18),(3.36,4.43),(4.75,5.68)]:
            rr=61
            path(reels,f'M{cx+rr*cos(a)} {cy+rr*sin(a)} A61 61 0 0 1 {cx+rr*cos(b)} {cy+rr*sin(b)}',stroke='#82767b',stroke_width=4.5)
        oval(reels,cx,cy,35,35,'#242126')
        oval(reels,cx,cy,32,32,'#fffffc')
        for j in range(6):
            rect(reels,cx-5,cy-35,10,10,'#101013',rx=1.8,transform=f'rotate({j*60+13} {cx} {cy})')
    path(reels,'M300 330 Q375 274 354 166 M228 341 Q274 340 312 307',stroke='#5d525c',stroke_width=4)
    mechanism=group(p,'cassette-bottom-mechanism')
    for x in (39,648):
        path(mechanism,f'M{x} 348 l4 64 29 29 -40 -3 -2 -88Z','#72606b')
        for j in range(4):
            line(mechanism,x+j*2,366,x+5+j*2,410,'#d4becb',1.6)
    for x in (150,535):
        rect(mechanism,x,345,19,92,paint('cassette-rim'),rx=4,transform=f'rotate({9 if x==150 else -9} {x} 345)')
    
    path(mechanism,'M132 444 L147 351 Q147 345 157 345 L553 345 Q560 345 562 355 L580 443 Z',paint('tape-base'),stroke='#271b25',stroke_width=8)
    for y in (357,362,367,386,392,399,408,415,422,429,436):
        line(mechanism,154-(y-357)*.17,y,555+(y-357)*.17,y,'#4f3d49',2,opacity=.54)
    for x in (91,619):
        oval(p,x,406,29,32,'#79636e');oval(p,x,406,25,28,paint('roller'))
        oval(p,x-5,396,4,9,'#382a32')
    rect(mechanism,323,357,55,38,'#5a404d',rx=7)
    oval(mechanism,352,377,18,17,paint('roller'))
    rect(mechanism,308,401,91,42,'#b6a8b1',rx=3,stroke='#342731',stroke_width=6)
    rect(mechanism,337,424,35,14,'#17151b',rx=3)
    for x,y,r in [(198,421,18),(260,413,14),(447,413,14),(513,421,18)]:
        oval(mechanism,x,y,r+5,r+5,'#6c5562')
        oval(mechanism,x,y,r,r,'#c8b9c2')
        oval(mechanism,x-1,y-1,r-4,r-3,'#fffefd')
        rect(mechanism,x+r+3,410,8,28,'#452d3b',rx=2)
        rect(mechanism,x-r-8,418,6,19,'#7c6671',rx=1.5)

# Display-scale readings (tenths of one axis unit) at the plotted indices.
PROFILE_VALUES = (
    (
        20, 20, 16, 15, 17, 16, 16, 16, 16, 18, 19, 19, 13, 28, 28, 12, 10, 6, 25, 25, 22, 22, 20, 19,
        16, 16, 13, 12, 6, 15, 15, 20, 22, 22, 15, 13, 13, 14, 13, 13, 16, 17, 22, 22, 15, 13, 12, 12,
        14, 17, 18, 14, 14, 14, 14, 13, 16, 16, 15, 15, 15, 14, 13, 14, 14, 16, 16, 16, 15, 14, 14, 20,
        20, 12, 11, 12, 14, 13, 16, 17, 22, 22, 16, 19, 20, 19, 19, 17, 14, 13, 12, 15, 14, 14, 14, 14,
        66, 21, 4, 54, 54, 24, 13, 14, 15, 15, 14, 12, 11, 11, 15, 16, 16, 15, 16, 16, 15, 13, 11, 11,
        10, 11, 11, 13, 13, 15, 15, 15, 14, 14, 12, 12, 12, 11, 12, 13, 14, 15, 15, 14, 15, 14, 12, 12,
        11, 14, 14, 14, 14, 14, 15, 15, 37, 37, 9, 5, 9, 14, 14, 12, 12, 12, 13, 34, 59, 8, 9, 8,
        24, 20, 14, 14, 14, 52, 24, 8, 10, 10, 5, 5, 5, 43, 61, 19, 33, 34, 57, 57, 8, 8, 33, 33,
        32, 19, 17, 17, 17,
    ),
    (
        6, 17, 14, 17, 12, 9, 12, 9, 13, 13, 6, 13, 6, 13, 12, 9, 8, 6, 15, 10, 33, 8, 6, 8,
        6, 12, 33, 23, 33, 21, 12, 17, 15, 17, 11, 22, 15, 22, 38, 36, 38, 17, 31, 31, 21, 74, 41, 13,
        12, 6, 8, 8, 21, 16, 22, 8, 7, 12, 8, 21, 21, 13, 12, 6, 113, 113, 39, 8, 7, 15, 9, 78,
        10, 8, 17, 9, 15, 19, 7, 21, 15, 31, 31, 12, 19, 12, 19, 11, 19, 24, 21, 21, 19, 24, 53, 49,
        6, 6, 8, 21, 17, 10, 10, 22, 17, 12, 8, 6, 6, 4, 10, 12, 8, 24, 19, 24, 12, 8, 13, 9,
        37, 37, 17, 30, 16, 10, 7, 13, 13, 8, 19, 12, 149, 149, 66, 37, 22, 37, 24, 13, 19, 17, 19, 14,
        19, 33, 20, 17, 14, 19, 19, 16, 3, 2, 19, 19, 17, 26, 22, 24, 14, 12, 51, 17, 53, 26, 19, 19,
        10, 21, 13, 26, 26, 15, 13, 11, 13, 8, 51, 51, 25, 19, 12, 17, 12, 11, 13, 11, 19, 19, 10, 12,
        9, 13, 10, 17, 10, 6, 12, 11, 65, 38, 23, 13, 11, 12, 10, 6, 6, 6, 10, 9, 17, 17, 11, 33,
        14, 33, 19, 13, 17, 16, 17, 15, 6, 15, 9, 13, 8, 19, 19, 11, 13, 8, 30, 30, 22, 12, 10, 12,
        22, 15, 12, 7, 49, 10, 51, 21, 16, 42, 15, 42, 30, 10, 15, 11, 15, 19, 14, 12, 7, 35, 9, 37,
        38, 24, 22, 12, 149, 149, 43, 19, 14, 10, 26, 17, 26, 20, 8, 8, 10, 33, 23, 10, 9, 22, 6, 6,
        17, 11, 6, 15, 12, 12, 8, 19, 26, 22, 24, 13, 21, 16, 6, 5, 3, 138, 37, 140, 30, 18, 63, 20,
        63, 19, 16, 17, 7, 69, 16, 69, 6, 5, 31, 7, 31, 21, 14, 8, 7, 10, 10, 10, 17, 11, 26, 26,
        15, 65, 37, 65, 27, 13, 12, 5, 8, 3, 30, 49, 41, 49, 29, 37, 22, 8, 17, 13, 44, 28, 6, 10,
        8, 22, 10, 22, 10, 6, 10, 6, 21, 19, 65, 38, 25, 81, 47, 13, 12, 7, 12, 7, 12, 15, 13, 13,
    ),
    (
        12, 14, 14, 14, 14, 32, 10, 9, 9, 10, 25, 26, 10, 12, 13, 13, 13, 14, 19, 18, 11, 11, 10, 13,
        21, 5, 10, 11, 17, 29, 29, 22, 23, 23, 24, 24, 22, 19, 21, 21, 11, 7, 20, 19, 21, 19, 17, 16,
        15, 19, 20, 13, 12, 18, 24, 25, 14, 14, 13, 13, 13, 14, 15, 17, 11, 12, 12, 12, 29, 30, 22, 21,
        21, 15, 16, 15, 14, 13, 11, 11, 11, 13, 31, 31, 26, 13, 17, 18, 19, 19, 14, 13, 15, 24, 24, 23,
        72, 21, 6, 71, 71, 42, 16, 17, 17, 15, 17, 17, 28, 29, 33, 34, 33, 10, 11, 10, 39, 21, 19, 18,
        16, 20, 20, 9, 13, 20, 18, 10, 11, 13, 35, 19, 19, 15, 17, 23, 13, 24, 23, 22, 8, 10, 11, 13,
        13, 14, 13, 14, 17, 9, 27, 28, 9, 9, 25, 10, 10, 11, 12, 21, 21, 19, 14, 15, 40, 41, 14, 14,
        15, 16, 16, 15, 14, 15, 16, 16, 16, 20, 22, 17, 14, 12, 11, 13, 11, 12, 13, 13, 14, 15, 14, 14,
        14, 14, 14, 14, 16,
    ),
    (
        3, 7, 5, 11, 150, 87, 7, 6, 18, 18, 8, 13, 6, 16, 7, 6, 14, 9, 20, 10, 18, 5, 4, 13,
        9, 38, 50, 21, 50, 42, 14, 18, 14, 18, 8, 13, 7, 13, 34, 17, 36, 24, 11, 29, 23, 13, 9, 9,
        11, 5, 11, 8, 9, 8, 9, 7, 6, 13, 9, 20, 27, 17, 27, 16, 9, 5, 3, 7, 6, 20, 13, 107,
        5, 4, 22, 15, 27, 48, 13, 48, 25, 27, 27, 10, 4, 2, 7, 6, 7, 4, 3, 30, 18, 29, 30, 24,
        5, 5, 20, 9, 9, 9, 9, 18, 20, 19, 16, 12, 13, 8, 13, 5, 4, 11, 5, 11, 29, 10, 29, 12,
        22, 22, 12, 11, 6, 13, 8, 38, 38, 18, 111, 53, 111, 38, 14, 27, 16, 11, 7, 6, 14, 7, 14, 9,
        9, 39, 13, 39, 20, 9, 7, 5, 5, 3, 20, 20, 11, 29, 22, 30, 19, 9, 11, 10, 30, 13, 30, 13,
        11, 41, 37, 39, 32, 8, 7, 5, 7, 4, 7, 9, 7, 11, 7, 11, 9, 5, 7, 5, 7, 18, 10, 16,
        9, 11, 6, 20, 18, 7, 9, 5, 11, 11, 7, 14, 10, 16, 14, 7, 11, 6, 20, 4, 34, 34, 13, 52,
        31, 29, 39, 32, 39, 24, 29, 29, 10, 14, 8, 64, 25, 66, 9, 9, 30, 19, 50, 16, 13, 14, 8, 13,
        11, 9, 22, 10, 36, 13, 38, 23, 16, 41, 19, 41, 5, 4, 14, 9, 14, 16, 8, 9, 7, 7, 5, 11,
        7, 5, 11, 7, 150, 23, 18, 22, 10, 16, 18, 14, 34, 22, 5, 3, 22, 20, 12, 57, 26, 57, 48, 26,
        48, 20, 5, 14, 11, 14, 5, 5, 11, 7, 50, 18, 50, 17, 5, 7, 3, 16, 11, 7, 22, 13, 18, 7,
        22, 25, 23, 23, 9, 57, 19, 59, 7, 3, 27, 17, 16, 25, 14, 14, 10, 11, 16, 9, 23, 13, 23, 11,
        5, 80, 30, 150, 106, 20, 20, 17, 9, 7, 43, 45, 33, 14, 7, 9, 9, 9, 11, 6, 11, 7, 14, 20,
        7, 22, 13, 11, 9, 8, 9, 7, 32, 11, 34, 13, 7, 13, 6, 14, 9, 6, 16, 9, 25, 25, 14, 9,
    ),
)

def profile(root,index):
    x,base,w,axis=LAYOUT['projections'][index]
    token=axis=='Token'
    g=group(root,'profile-'+('abacus' if index<2 else 'cassette')+'-'+axis.lower())
    heights=PROFILE_VALUES[index]
    dx=w/len(heights)
    color=PALETTE['blue' if token else 'orange']
    # Each bar is an independent datum in token or channel index order.
    bars=group(g,g.get('id')+'-bars')
    for i,v in enumerate(heights):
        h=v*(1.04 if token else .56)
        rect(bars,round(x+i*dx,3),round(base-h,3),round(dx*(.91 if token else .82),3),round(h,3),color)
    xstep=60.6 if token else 58.8
    for i in range(5):
        label(g,x+i*xstep,base+20.7,i*(50 if token else 100),14)
    for i in range(2 if token else 4):
        label(g,680.2 if token else 688.0,base+4.9-i*(52 if token else 28),i*5,14,anchor='end')
    label(g,822.9,base+39.8,axis,16.6)
    label(g,664.5,base-(42 if token else 42),'Value',16.5,angle=-90)

def plot_axes(g):
    # Perspective skews the vertical axis slightly left as its value increases.
    front=(454.7,266.6)
    for x,y in [(301.8,179),(607.8,178.4)]:
        line(g,*front,x,y,'#111111',1.05)
    line(g,301.8,179,295.1,33.7,'#111111',1.05)
    for i in range(7):
        x=301.8-i*1.07
        y=179-i*23.28
        line(g,x-3,y+1,x+1.8,y-1,'#171717',.65)
        label(g,x-(10.6 if i==0 else 6.8),y+2.8+.45*i-.05*i*i,i*100,7.2,anchor='end')
    for i in range(8):
        x=464.2+i*18.98
        y=261.3-i*10.98
        line(g,x-1,y-.6,x+2,y+1,'#151515',.6)
        label(g,x+.1+.18*i*(8-i),y+19.2-.63*i+.057*i*i,i*50,7.3)
        x=445-i*18.70
        y=261.2-i*10.66
        line(g,x-1.6,y+.8,x+1.2,y-.7,'#151515',.6)
        label(g,x-.55-.16*i*(7-i),y+18.3-.54*i+.037*i*i,i*25,7.3)
    label(g,554.5,252.2,'Channel',10.3,angle=-31)
    label(g,353.9,253,'Token',10.3,angle=30)

# Manually located salient needle peaks (projected base x,y and tip height).
# Their footprints lie on narrow ridges in the channel direction.
PEAKS = (
    [(416,125,9),(419,122,41),(422,122,34),(428,128,41),(436,133,29),(444,137,55),
     (512,144,43),(515,145,48),(526,143,14),(549.5,194.8,139.8)],
    [(360,474,25),(387,489,25),(405.8,502,40),(430,488,21),
     (444.8,440,59),(454.2,445,51),(464.5,423,66),(470.5,453,106),(473.6,454.7,112),
     (482,458.5,112),(487.4,433.6,121),(493.5,437,75),(501.5,441,129),
     (513.8,446.5,89),(522,449.4,86),(531.4,455,82),(541,460,45),
     (552.2,466,33),(562.4,470,71),(525.6,482,56),(539,489,42),
     (545.3,491.2,49),(554.8,496,54),(309.6,473,14),(320,476,7)]
)

def ridge_points(row):
    rng=Random(485+row)
    peaks=list(PEAKS[row])
    # Successive token samples on outlier channels project onto diagonal lines.
    ridges=([(140,45),(280,24),(82,9)] if row==0 else
            [(280,18),(353,60),(107,19),(0,14)])
    for channel,height in ridges:
        for t in range(0,198,2):
            x=454.6+.379*channel-.74*t
            y=259.6-.217*channel-.417*t
            amplitude=height*(.18+.82*(1-t/197))**1.3 *rng.random()**1.7
            peaks.append((x,y,amplitude))
    if row: # Normalize the measured lower-row positions to local plot space.
        peaks[:len(PEAKS[row])]=[(x,y-LAYOUT['rows'][row],h) for x,y,h in PEAKS[row]]
    return sorted(peaks,key=lambda point:point[1])

def surface(root,row):
    dy=LAYOUT['rows'][row]
    g=group(root,['abacus-activations','cassette-activations'][row],transform=f'translate(0 {dy})')
    mesh=group(g,g.get('id')+'-surface')
    rng=Random(13+row)
    def project(c,t,h=0):
        return 454.6+.379*c-.74*t,259.6-.217*c-.412*t+8.5*(c/384)*(t/197)-h
    polygon(mesh,[project(0,0),project(383,0),project(383,197),project(0,197)],PALETTE['surface'])
    # Narrow ribbons sampled in token order emulate the dense activation mesh.
    for t in reversed(range(198)):
        points=[]
        for c in range(0,385,3):
            noise=rng.expovariate(1.8)+.22*sin((c+t)/12)
            points.append(project(c,t,noise))
        shift=rng.randint(-3,5)
        color=f'#{60+shift:02x}{77+shift:02x}{191+shift:02x}'
        polygon(mesh,points+[project(384,t),project(0,t)],color,
                stroke=color,stroke_width=.32)
    # Foreshortened strands on the near-facing slope of the original mesh.
    for band in range(1,31):
        yy=102+band*5.0
        half=145*min((yy-102)/74,(259-yy)/82)
        if half>0:
            line(mesh,454-half,yy,454+half,yy,'#8c9bea',.43,opacity=.29)
    spikes=group(g,g.get('id')+'-peaks')
    for x,y,h in ridge_points(row):
        w=.6+min(h,37)*(.078 if row else .067)
        if h>127 and abs(x-(501.5 if row else 549.5))<.01: shades=('#af223a','#ee9ba5')
        elif h>85: shades=('#a9c1f5','#fbd5b8')
        elif h>7: shades=('#809ef1','#c9daf9')
        else: shades=('#596fd7','#8196e9')
        if h>33:
            mat='red-peak' if shades[0]=='#af223a' else ('warm-peak' if h>85 else 'cool-peak')
            shades=(paint(mat),paint(mat))
        if h>45:
            w=1.15 if h>95 else 1.35
        tip=(x+h*.018,y-h)
        polygon(spikes,[(x-w,y-.3),(x,y+.4),tip],shades[0])
        polygon(spikes,[(x,y+.4),(x+w*.6,y+.6),tip],shades[1])
    plot_axes(group(g,g.get('id')+'-axes'))

def main():
    w,h=LAYOUT['size']
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
    elem(svg,'title').text='Layer 22 output projection input activations for two example images'
    materials(elem(svg,'defs'))
    rect(svg,0,0,w,h,PALETTE['paper'])
    abacus(svg)
    cassette(svg)
    for row in range(2): surface(svg,row)
    for i in range(4): profile(svg,i)
    x,y,dy=LAYOUT['line_numbers']
    margin=group(svg,'right-margin-line-numbers')
    for i in range(17): label(margin,x,y+dy*i,i+1,20,PALETTE['numbers'],'serif','end')
    ET.indent(svg)
    ET.ElementTree(svg).write(Path(__file__).with_name('replica.svg'), encoding='utf-8', xml_declaration=True)

if __name__=='__main__':
    main()
