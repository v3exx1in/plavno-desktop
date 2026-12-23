import sys,math,glob
from PIL import Image,ImageDraw
R=sys.argv[1]+'/Telegram/Resources/art/'
def icon(n,margin=0.0):
    s=4; N=n*s; im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im); m=N*margin
    g=Image.linear_gradient('L').resize((N,N)); bg=Image.composite(Image.new('RGBA',(N,N),(28,120,220,255)),Image.new('RGBA',(N,N),(64,178,250,255)),g)
    mask=Image.new('L',(N,N),0); ImageDraw.Draw(mask).ellipse((m,m,N-m-1,N-m-1),fill=255); im.paste(bg,(0,0),mask)
    D=N-2*m; w=D*.62; h=D*.56
    for k,a in enumerate((255,215,165)):
        y0=N/2+(k-1)*h*.36; top=[];bot=[]
        for i in range(61):
            u=i/60; x=N/2-w/2+w*u; y=y0+math.sin(u*2*math.pi)*h*.11; e=h*.085*min(1,math.sqrt(max(0,1-(2*u-1)**8)))
            top.append((x,y-e)); bot.append((x,y+e))
        l=Image.new('RGBA',(N,N),(255,255,255,0)); ImageDraw.Draw(l).polygon(top+bot[::-1],fill=(255,255,255,a)); im=Image.alpha_composite(im,l)
    return im.resize((n,n),Image.LANCZOS)
for f in glob.glob(R+'icon[0-9]*.png')+[R+'icon_round512@2x.png']: icon(Image.open(f).size[0],.04).save(f)
icon(256,.08).save(R+'logo_256.png'); icon(256).save(R+'logo_256_no_margin.png')
sizes=[16,20,24,32,40,48,64,128,256]
ims=[icon(n) for n in sizes]; ims[-1].save(R+'icon256.ico',sizes=[(n,n) for n in sizes],append_images=ims[:-1])
ims[-1].save(sys.argv[2])
