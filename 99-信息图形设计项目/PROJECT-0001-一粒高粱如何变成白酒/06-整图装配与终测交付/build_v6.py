from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT=Path(__file__).parent/'PROJECT-0001-一粒高粱如何变成白酒'
OUT=ROOT/'06-整图装配与终测交付'
ASSET=ROOT/'05-设计规范与数字资产'/'图符资产'/'酿造主插画-v6.png'
W,H=1800,2700
im=Image.new('RGB',(W,H),'#FFFFFF'); d=ImageDraw.Draw(im)
ink='#182a30'; blue='#137f99'; pale='#d9eff3'; red='#d16d72'; muted='#65777c'; line='#c8d9dd'
reg='C:/Windows/Fonts/msyh.ttc'; bold='C:/Windows/Fonts/msyhbd.ttc'; serif='C:/Windows/Fonts/NotoSerifSC-VF.ttf'
def ft(n,b=False,s=False):return ImageFont.truetype(serif if s else bold if b else reg,n)
def txt(x,y,t,size=28,color=ink,b=False,s=False):d.text((x,y),t,font=ft(size,b,s),fill=color)
def lines(x,y,ss,size=25,step=39,color=ink):
 for i,t in enumerate(ss):txt(x,y+i*step,t,size,color)
def rule(x1,y1,x2,y2,color=line,w=2):d.line((x1,y1,x2,y2),fill=color,width=w)
def pill(x,y,w,label,color=blue):
 d.rectangle((x,y,x+w,y+56),fill='#f0f8f9',outline=color)
 txt(x+19,y+9,label,26,color,True)
def arrow(points,color=blue,w=5):
 d.line(points,fill=color,width=w); x1,y1=points[-2];x2,y2=points[-1]
 import math
 a=math.atan2(y2-y1,x2-x1);q=18
 d.polygon([(x2,y2),(x2-q*math.cos(a-.55),y2-q*math.sin(a-.55)),(x2-q*math.cos(a+.55),y2-q*math.sin(a+.55))],fill=color)
def section(x,y,num,title):
 txt(x,y,num,34,blue,True);txt(x+75,y-2,title,42,ink,True);rule(x,y+57,x+510,y+57,blue,4)

# 标题与读图导语
txt(85,52,'工艺图解  /  TRADITIONAL BAJIU',25,blue,True)
txt(80,100,'一粒高粱如何变成白酒？',76,ink,True,s=True)
txt(85,220,'以传统浓香型固态酿造为例',33,ink,True)
txt(85,278,'看清两条去向：蒸馏取得的原酒去贮存，酒醅加曲发酵后进入下一轮。',29,muted)
rule(85,347,1715,347,ink,3)

# 主流程，几何与文案单独控制
txt(85,380,'01  一眼读懂工艺路线',42,ink,True)
txt(85,442,'新粮入甑，上一轮酒醅也回到配醅；蒸馏后，物料分成两条去向。',27,muted)
flow=[(85,'五粮原料',182),(337,'甄选破碎',182),(590,'配醅',152),(838,'混蒸混烧',196)]
for x,label,w in flow:pill(x,510,w,label)
for x1,x2 in [(267,337),(519,590),(742,838)]:arrow([(x1,538),(x2-8,538)])
pill(590,593,220,'上轮酒醅',blue);arrow([(700,593),(700,574)])
txt(1090,486,'蒸馏后分路',29,blue,True)
pill(1090,531,112,'原酒',red);pill(1240,531,168,'分级贮存',red);pill(1440,531,227,'勾调与灌装',red)
arrow([(1034,537),(1090,559)],red);arrow([(1202,559),(1238,559)],red);arrow([(1408,559),(1438,559)],red)
pill(1090,609,112,'酒醅',blue);pill(1240,609,106,'摊凉');pill(1378,609,106,'加曲');pill(1515,609,153,'入池发酵')
arrow([(1034,555),(1068,555),(1068,637),(1090,637)]);arrow([(1202,637),(1238,637)]);arrow([(1346,637),(1376,637)]);arrow([(1484,637),(1513,637)])
txt(1110,680,'酒曲在摊凉后加入；发酵成熟的酒醅参与下一轮配醅。',24,muted)
for xx in range(1668,699,-26):rule(xx,728,max(700,xx-15),728,blue,3)
for yy in range(670,728,26):rule(1668,yy,1668,min(728,yy+14),blue,3)
arrow([(700,728),(700,654)],blue,3)
txt(830,700,'下一轮酒醅回到配醅',22,blue,True)
rule(85,751,1715,751,line,2)

# 独立生成的主画面资产，文字与指示线留在可控装配轨
hero=Image.open(ASSET).convert('RGB')
hero.thumbnail((1590,1000))
im.paste(hero,(105,800))
txt(85,775,'02  窖池与蒸馏：两处不同的作用',42,ink,True)
txt(105,1765,'发酵',38,blue,True);txt(105,1816,'微生物参与酒精与风味物质的形成。',26,ink)
txt(910,1765,'蒸馏',38,red,True);txt(910,1816,'加热并冷凝，分离和富集已产生的酒精。',26,ink)
rule(85,1875,1715,1875,line,2)

# 详细但分层的信息区：材料、原理、误读边界
section(85,1910,'03','原料与酒曲')
lines(85,1995,['高粱、大米、小麦、糯米、玉米是资料所列原粮。','“一粒高粱”是故事入口，不表示只用高粱。','酒曲参与糖化与发酵，提供微生物及酶。'],27,43)
section(925,1910,'04','两种物料的去向')
lines(925,1995,['原酒：摘取后分级贮存，再进入后续环节。','酒醅：出甑摊凉、加曲、入池发酵；','发酵成熟后出池，参与下一轮配醅。'],27,43)
rule(85,2165,1715,2165,line,2)
section(85,2200,'05','关键术语')
lines(85,2285,['酒醅：含粮食固形物的发酵物料。','窖泥：窖池内壁的泥层。','混蒸混烧：原料蒸煮与蒸馏取酒结合于甑内。'],27,43)
section(925,2200,'06','怎样读这张图')
lines(925,2285,['实线箭头表示本轮的工艺去向。','发酵成熟的酒醅回到配醅，表示下一轮。','部分酒醅会丢糟；图形面积不表示物料比例。'],27,43)
rule(85,2460,1715,2460,ink,3)
txt(85,2485,'资料与边界',29,blue,True)
lines(85,2530,['依据：中国非物质文化遗产网、商务部老字号数字博物馆、人民网及市场监管总局资料。',
              '以公开的传统浓香型工艺描述为范围；后续勾调灌装采用一般白酒流程资料。',
              '本图展示工艺关系，不代表逐批配比、时长、产量或设备尺寸。'],22,35,muted)
OUT.mkdir(parents=True,exist_ok=True)
im.save(OUT/'一粒高粱如何变成白酒-结构重制-v6.png',optimize=True)

