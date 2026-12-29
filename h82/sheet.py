import sys,glob; from PIL import Image,ImageDraw
fs=sorted(glob.glob('dressed/*.jpg')) or sorted(glob.glob('all/**/*.jpg',recursive=True)); fs=fs[::max(1,-(-len(fs)//60))]; W=int(sys.argv[1]); c=int(sys.argv[2]); per=int(sys.argv[3])
for s in range(0,len(fs),per):
    g=[Image.open(f).convert('RGB') for f in fs[s:s+per]]; H=W*g[0].height//g[0].width; r=-(-len(g)//c); S=Image.new('RGB',(c*W,r*H))
    for i,m in enumerate(g): S.paste(m.resize((W,H),Image.LANCZOS),(i%c*W,i//c*H)); ImageDraw.Draw(S).text((i%c*W+6,i//c*H+4),fs[s+i].split('/')[-1][:-4],fill='yellow',stroke_width=2,stroke_fill='black')
    S.save(f'sheet{s//per}.jpg',quality=88)
