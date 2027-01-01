RATE="+8%"
SEG=[
('N', 'He lost his wife. So his crew named a crater on the Moon after her.', 0.3),
('N', 'Reid Wiseman was raising two girls alone when NASA picked him to fly around the Moon.', 0.3),
('N', 'Just before launch, his crewmates had an idea. Name a crater after Carroll.', 0.25),
('V', 'conf1', 0.3),
('N', "So Jeremy said he'd do it. Jeremy's Canadian. He also brought the maple cookies.", 0.5),
('V', 'hl0', 0.1),
('V', 'hl1', 0.3),
('V', 'hl2', 0.3),
('N', "Reid put his hand on Jeremy's. He was trembling.", 0.1),
('S', 2.8),
('V', 'hou', 0.5)]
V={"conf1":dict(src="raw/confa.m4a",a=275.7,b=278.02,who="Reid Wiseman, from space",caps=[(0,"And I said, but I can't give the speech.")]),
"hl0":dict(src="raw/hl.mp4",a=37.6,b=40.5,who="Jeremy Hansen, radio from Orion",caps=[(0,"We lost a loved one."),(1.9,"Her name was Carroll.")]),
"hl1":dict(src="raw/hl.mp4",a=42.42,b=46.4,who="Jeremy Hansen, radio from Orion",caps=[(0,"The spouse of Reid,"),(1.4,"the mother of Katie and Ellie.")]),
"hl2":dict(src="raw/hl.mp4",a=63.05,b=65.4,who="Jeremy Hansen, radio from Orion",caps=[(0,"And we would like to call it Carroll.")]),
"hou":dict(src="raw/hl.mp4",a=114.98,b=118.1,who="Mission Control, Houston",caps=[(0,"Integrity and Carroll Crater,"),(2.2,"loud and clear.")])}
D='eq=gamma=1.35:brightness=.03'
K='eq=contrast=1.5:brightness=-.02'
SHOTS=[((0,0),"raw/prof.v.mp4",151.5,.435,.5,1,dict(mv=.1)),((0,4),"raw/art002e012153.jpg",0,.5,.5,2.4,dict(mv=.6,eq=K)),
((1,0),"raw/prof.v.mp4",155.2,.495,.5,1),((1,7),"raw/prof.v.mp4",162.1,.5,.5,1),((1,11),"raw/hl.mp4",131,.58,.6,1),
((2,0),"raw/walk.v.mp4",40,.5,.45,1.15,dict(mode="band",ar=1.5)),((2,8),"raw/prof.v.mp4",152.4,.49,.4,1.25),
((3,0),"raw/confs.v.mp4","conf",.30,.45,1.1),((4,0),"raw/conf.v.mp4",50,.78,.5,1),((4,6),"raw/conf.v.mp4",60,.66,.4,1),((4,8),"raw/walk.v.mp4",47,.19,.4,1.5),
((5,0),"raw/hl.mp4",37.6,.43,.4,1.1,dict(eq=D)),((5,1),"raw/prof.v.mp4",152.0,.435,.5,1.05),((6,1),"raw/prof.v.mp4",158.9,.49,.5,1),
((7,0),"raw/art002e012153.jpg",0,.5,.5,3,dict(mv=.5,eq=K)),((8,0),"raw/hl.mp4",86.5,.43,.35,1.1,dict(eq=D)),((9,0),"raw/hl.mp4",92,.43,.35,1.1,dict(eq=D)),
((10,0),"raw/hl.mp4",131,.58,.6,1,dict(mv=.08,cap=520))]
CAPY=1200
CFG=dict(key=-2,mood="warm")
