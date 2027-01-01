RATE="+8%"
SEG=[
('N', 'His wife was in labor. He was hanging off the outside of a space station.', 0.2),
('N', "It was Randy Bresnik's first spacewalk. And he'd asked for no baby news until he was back inside.", 0.2),
('N', 'Six hours later, still no baby. So, he went to bed.', 0.3),
('N', "At home, his little boy thought he was naming her. He'd picked Nemo.", 0.2),
('N', 'Then, in the morning, Rebecca called.', 0.25),
('V', 'radio', 0.3),
('N', "Out there, he said, was the second most stunning thing he'd ever seen. First was the first time he saw Rebecca.", 0.3),
('V', 'third', 0.6)]
V={"radio":dict(src="raw/wShC3skrPLo.mkv",a=12.3,b=19.3,who="Randy Bresnik, over the radio",caps=[(0,"At 11:04 last night,"),(3.9,"Abigail Mae Bresnik"),(5.8,"joined the NASA family.")]),
"third":dict(src="raw/hla.m4a",a=2083.55,b=2092.15,who="Randy Bresnik (EVA = spacewalk)",af="highpass=f=150,lowpass=f=6500,afftdn=nr=16",caps=[(0,"But I think once I get to see"),(2.1,"the pictures today"),(3.7,"of our new daughter,"),(5.0,"EVA is going to have to"),(5.95,"take a third place.")])}
B=lambda ar,**k:dict(mode="band",ar=ar,**k)
SHOTS=[((0,0),"raw/s129e007213.jpg",0,.47,.42,1.35,dict(mv=.22)),((0,5),"raw/eva.v.mp4",33,.55,.5,1,B(1.3,mv=.12)),((0,9),"raw/iss021e030599.jpg",0,.42,.46,1.08,dict(mv=.15)),
((1,0),"raw/eva.v.mp4",300,.5,.45,1,B(.96)),((1,6),"raw/iss021e030631.jpg",0,.62,.45,1.08,dict(mv=.12)),((1,13),"raw/s129e007259.jpg",0,.5,.46,1.08,dict(mv=.12)),
((2,0),"raw/eva.v.mp4",133.5,.5,.5,1,B(1.3)),((2,6),"raw/s129e007272.jpg",0,.35,.46,1.08,dict(mv=.1)),
((3,0),"raw/s129e007272.jpg",0,.3,.62,1.7,dict(mv=.1)),((3,10),"raw/eva.v.mp4",303,.5,.45,1.1,B(.96)),
((4,0),"raw/s129e007272.jpg",0,.2,.45,1.9,dict(mv=.15)),((5,0),"raw/wShC3skrPLo.mkv",12.3,.5,.5,1,B(1.33)),((5,3.8),"raw/wShC3skrPLo.mkv",150.5,.5,.5,1,B(1.33)),
((6,0),"raw/s129e007213.jpg",0,.5,.46,1.08,dict(mv=.1)),((6,6),"raw/eva.v.mp4",64,.5,.5,1,B(1.3)),((6,13),"raw/eva.v.mp4",316,.5,.45,1,B(.96)),
((7,0),"raw/eva.v.mp4",325.79,.5,.45,1,B(.96,mv=.1))]
CAPY=1200
CFG=dict(key=0,mood="light")
