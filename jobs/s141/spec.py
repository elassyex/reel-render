RATE="+8%"
SEG=[
('N', 'She wanted to make her little boy a dinosaur. Small problem. She was in space.', 0.3),
('N', 'So Karen Nyberg took the lining from Russian food containers, and stuffed it with bits of her own T-shirt.', 0.35),
('N', "Jack was three. Before launch, she'd said the hard part out loud.", 0.2),
('V', 'pre', 0.3),
('N', 'So every day, she filmed him a little video. Dad usually played it before bed.', 0.4),
('N', "Almost seven years later, it was Dad's turn. Doug Hurley, on SpaceX's first crewed flight.", 0.3),
('N', "So Jack and the other astronaut's son gathered every dinosaur from both houses, and took a vote.", 0.25),
('N', 'Tremor won. So Tremor flew.', 0.35),
('V', 'bob', 0.5)]
V={"pre":dict(src="raw/prea.m4a",a=390.4,b=394.05,who="Karen Nyberg, before launch",caps=[(0,"I will miss his first day of school,"),(1.5,"which, of course, makes me sad.")]),
"bob":dict(src="raw/tour.a.m4a",a=81.35,b=86.25,who="Bob Behnken, in orbit with Tremor",caps=[(0,"I'm sure they would rather be here,"),(1.95,"given the opportunity,"),(3.0,"but hopefully they're proud of this as well.")])}
B=lambda ar,**k:dict(mode="band",ar=ar,**k)
SHOTS=[((0,0),"raw/hair.v.mp4",15.5,.46,.5,1,dict(mv=.08)),((0,7),"raw/iss037e002783.jpg",0,.37,.45,1,B(1.15,mv=.1)),((0,9),"raw/hair.v.mp4",40,.46,.5,1),
((1,0),"raw/hair.v.mp4",28,.45,.5,1),((1,3),"raw/iss037e002783.jpg",0,.55,.35,1.35,dict(mv=.12)),((1,10),"raw/iss037e002783.jpg",0,.42,.55,1.7,dict(mv=.15)),
((2,0),"raw/jsc2013e030450.jpg",0,.25,.62,1.25,dict(mv=.12)),((2,3),"raw/201305280065HQ.jpg",0,.5,.5,1,B(.96,mv=.08)),
((3,0),"raw/pres.v.mp4","pre",.5,.5,1),((4,0),"raw/201305280062HQ.jpg",0,.3,.45,1,dict(mv=.1)),((4,9),"raw/jsc2013e030450.jpg",0,.2,.6,1.7,dict(mv=.1)),
((5,0),"raw/NHQ202005270012.jpg",0,.5,.5,1,B(1,mv=.1)),((5,8),"raw/KSC-20200530-PH-BDG01_0050.jpg",0,.52,.6,1.3,dict(mv=.1)),
((6,0),"raw/KSC-20200530-PH-KLS01_0210.jpg",0,.6,.4,1,B(1.2,mv=.1)),((6,7),"raw/tour.v.mp4",67,.6,.5,1),((7,0),"raw/tour.v.mp4",75.5,.55,.55,1),((7,2),"raw/tour.v.mp4",81,.58,.5,1),
((8,0),"raw/tour.v.mp4",84.59,.6,.5,1)]
CAPY=1200
CFG=dict(key=2,mood="light")
