"""Render all six lab 3 diagrams (Python 3, Pillow).
Run: python assets/lab3_render.py
DejaVu Sans is used where available; set LAB3_FONT_DIR if needed.
All coordinates refer to the unscaled canvas; output is rendered at 2x.
"""
from pathlib import Path
import math
import os
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
S = 2
BLACK = "#181818"
WHITE = "#ffffff"
FONT_DIRS = [
    Path(os.environ.get("LAB3_FONT_DIR", "/usr/share/fonts/truetype/dejavu")),
    Path("/opt/homebrew/share/fonts"), Path("/Library/Fonts"),
    Path("/System/Library/Fonts/Supplemental"),
]
def font(size, bold=False):
    for folder in FONT_DIRS:
        for name in (["DejaVuSans-Bold.ttf", "Arial Bold.ttf"] if bold else ["DejaVuSans.ttf", "Arial.ttf"]):
            if (folder/name).exists():
                return ImageFont.truetype(str(folder/name), size*S)
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size*S)

def pt(p): return tuple(round(v*S) for v in p)

class Diagram:
    def __init__(self, w, h):
        self.im = Image.new("RGB", (w*S, h*S), WHITE)
        self.d = ImageDraw.Draw(self.im)
    def text(self, x, y, t, size=21, bold=False, align="center", anchor="mm", bg=False):
        f = font(size,bold)
        p = pt((x,y))
        # Pillow's multiline anchors are restricted; use explicit bounding boxes.
        bbox = self.d.multiline_textbbox((0,0), t, font=f, spacing=4*S, align=align)
        w,h=bbox[2]-bbox[0],bbox[3]-bbox[1]
        left = p[0] - (w/2 if anchor[0]=="m" else w if anchor[0]=="r" else 0)
        top = p[1] - (h/2 if anchor[1]=="m" else h if anchor[1]=="b" else 0)
        if bg: self.d.rectangle((left-4*S,top-3*S,left+w+4*S,top+h+3*S),fill=WHITE)
        self.d.multiline_text((left-bbox[0],top-bbox[1]),t,font=f,fill=BLACK,spacing=4*S,align=align)
    def rect(self,x,y,w,h,rounded=0,fill=WHITE):
        bounds=(*pt((x-w/2,y-h/2)),*pt((x+w/2,y+h/2)))
        if rounded: self.d.rounded_rectangle(bounds,radius=rounded*S,fill=fill,outline=BLACK,width=2*S)
        else: self.d.rectangle(bounds,fill=fill,outline=BLACK,width=2*S)
    def action(self,x,y,w,h,t):
        self.rect(x,y,w,h,rounded=12)
        self.text(x,y,t)
        return (x,y,w,h)
    def diamond(self,x,y,w,h,t=""):
        points=[(x,y-h/2),(x+w/2,y),(x,y+h/2),(x-w/2,y)]
        self.d.polygon([pt(p) for p in points],fill=WHITE)
        self.d.line([pt(p) for p in points+[points[0]]],fill=BLACK,width=2*S,joint="curve")
        if t: self.text(x,y,t,size=20)
        return (x,y,w,h)
    def merge(self,x,y): return self.diamond(x,y,38,38)
    def circle(self,x,y,final=False):
        if final:
            self.d.ellipse((*pt((x-15,y-15)),*pt((x+15,y+15))),fill=WHITE,outline=BLACK,width=2*S)
        r=9 if final else 10
        self.d.ellipse((*pt((x-r,y-r)),*pt((x+r,y+r))),fill=BLACK)
    def line(self, pts, dashed=False, width=2):
        for a,b in zip(pts,pts[1:]):
            if a==b: continue
            assert a[0]==b[0] or a[1]==b[1], (a,b)
            if dashed:
                dx,dy=b[0]-a[0],b[1]-a[1]
                length=math.hypot(dx,dy)
                for i in range(0,math.ceil(length),14):
                    j=min(i+8,length)
                    self.d.line([pt((a[0]+dx*i/length,a[1]+dy*i/length)),pt((a[0]+dx*j/length,a[1]+dy*j/length))],fill=BLACK,width=width*S)
            else: self.d.line([pt(a),pt(b)],fill=BLACK,width=width*S)
    def arrow(self,pts,kind="open",dashed=False):
        self.line(pts,dashed)
        a,b=pts[-2:]
        dx,dy=b[0]-a[0],b[1]-a[1]
        n=math.hypot(dx,dy); ux,uy=dx/n,dy/n
        wings=[(b[0]-12*ux-5*uy,b[1]-12*uy+5*ux),(b[0]-12*ux+5*uy,b[1]-12*uy-5*ux)]
        if kind=="filled": self.d.polygon([pt(wings[0]),pt(b),pt(wings[1])],fill=BLACK)
        else: self.d.line([pt(wings[0]),pt(b),pt(wings[1])],fill=BLACK,width=2*S,joint="curve")
    def label(self,x,y,t,anchor="mm"): self.text(x,y,t,size=17,anchor=anchor)
    def save(self,name): self.im.save(BASE/(name+".png"),dpi=(192,192),optimize=True)

def top(b): x,y,w,h=b;return (x,y-h/2)
def bottom(b): x,y,w,h=b;return (x,y+h/2)
def left(b): x,y,w,h=b;return (x-w/2,y)
def right(b): x,y,w,h=b;return (x+w/2,y)
def down(d,a,b): d.arrow([bottom(a),top(b)])

# 1. Cascade of attribute matching
d=Diagram(1290,1910)
x=530
d.circle(x,45)
m0=d.merge(x,105)
rules=d.action(x,180,360,70,"Поиск кандидатов\nпо правилам")
r=d.diamond(x,300,450,108,"Соответствие однозначно\nи совместимо?")
emb=d.action(x,420,360,70,"Векторное сопоставление\nс учётом контекста")
e=d.diamond(x,540,510,116,"Порог, разрыв кандидатов\nи совместимость достаточны?")
allow=d.diamond(x,670,475,108,"LLM разрешена, доступна\nи бюджет не исчерпан?")
llm=d.action(x,800,360,70,"Оценить кандидатов\nс помощью LLM")
l=d.diamond(x,920,470,108,"Ответ допустим и принят\nпо заданным критериям?")
mreview=d.merge(x,1010)
review=d.action(x,1090,360,70,"Сохранить кандидатов\nна ручную проверку")
decision=d.diamond(x,1210,320,100,"Решение\nоператора?")
fix=d.action(x,1320,330,70,"Выбрать или исправить\nцелевой атрибут")
skip=d.action(225,1320,260,76,"Отметить отсутствие\nсоответствия")
mm=d.merge(x,1400)
m1=d.merge(1000,540);m2=d.merge(1000,920);m3=d.merge(1000,1460)
approved=d.action(1000,1550,400,70,"Сохранить подтверждённое\nсоответствие и метод")
mf=d.merge(x,1660)
next_=d.diamond(x,1760,320,94,"Есть ещё\nатрибуты?")
d.circle(x,1870,True)
d.arrow([(x,55),top(m0)]);down(d,m0,rules);down(d,rules,r)
d.arrow([right(r),(1000,300),top(m1)]);d.label(790,283,"[да]")
down(d,r,emb);d.label(546,370,"[нет]","lm")
down(d,emb,e)
d.arrow([right(e),left(m1)]);d.label(860,523,"[да]")
down(d,e,allow);d.label(546,609,"[нет]","lm")
down(d,allow,llm);d.label(546,735,"[да]","lm")
d.arrow([left(allow),(225,670),(225,1010),left(mreview)]);d.label(260,652,"[нет]")
down(d,llm,l)
d.arrow([right(l),left(m2)]);d.label(850,903,"[да]")
down(d,m1,m2)
down(d,l,mreview);d.label(546,985,"[нет]","lm")
down(d,mreview,review);down(d,review,decision)
d.arrow([left(decision),(225,1210),top(skip)]);d.label(284,1192,"[отклонить]")
down(d,decision,fix);d.label(546,1272,"[исправить]","lm")
d.arrow([right(decision),(790,1210),(790,1400),right(mm)]);d.label(748,1192,"[подтвердить]")
down(d,fix,mm)
d.arrow([bottom(mm),(530,1460),left(m3)])
down(d,m2,m3);down(d,m3,approved)
d.arrow([bottom(approved),(1000,1660),right(mf)])
d.arrow([bottom(skip),(225,1660),left(mf)])
down(d,mf,next_)
d.arrow([left(next_),(40,1760),(40,105),left(m0)]);d.label(265,1742,"[да]")
d.arrow([bottom(next_),(530,1855)]);d.label(546,1820,"[нет]","lm")
d.save("lab3_activity")

# 2. AS-IS
d=Diagram(850,1130)
x=490
d.circle(x,45)
a=d.action(x,120,420,68,"Разработчик получает каталог")
b=d.action(x,225,420,68,"Вручную изучает схему\nи примеры значений")
m=d.merge(x,325)
c=d.action(x,410,420,68,"Вручную задаёт соответствия\nи правила преобразования")
e=d.action(x,515,420,68,"Пишет или изменяет импортёр")
f=d.action(x,620,420,68,"Выполняет импорт\nи проверяет результат")
q=d.diamond(x,755,390,110,"Ошибки или\nизменение схемы?")
g=d.action(x,920,450,78,"Передаёт подготовленные данные\nонлайн-консультанту")
d.circle(x,1060,True)
d.arrow([(x,55),top(a)])
for u,v in [(a,b),(b,m),(m,c),(c,e),(e,f),(f,q),(q,g)]:down(d,u,v)
d.arrow([left(q),(65,755),(65,325),left(m)]);d.label(190,737,"[да]")
d.label(509,843,"[нет]","lm")
d.arrow([bottom(g),(x,1045)])
d.save("lab3_as_is")

# 3. TO-BE
d=Diagram(1360,1710)
x=670
d.circle(x,48)
a=d.action(x,135,440,74,"Оператор задаёт источник\nи запускает импорт")
b=d.action(x,250,440,74,"Система читает каталог\nи фиксирует версию схемы")
c=d.diamond(x,390,600,128,"Есть полный набор совместимых\nподтверждённых соответствий?")
auto=d.action(x,520,440,76,"Автоматическое сопоставление:\nправила, эмбеддинги, LLM")
e=d.diamond(x,650,410,104,"Есть спорные\nсоответствия?")
f=d.action(x,765,410,70,"Оператор проверяет\nтолько спорные атрибуты")
m1=d.merge(x,850);m2=d.merge(x,940)
g=d.action(x,1030,450,76,"Нормализовать и валидировать\nкаждый товар")
h=d.diamond(x,1170,430,104,"Запуск завершён\nуспешно?")
i=d.action(305,1310,520,86,"Сохранить ошибки и журнал;\nоставить прежний опубликованный\nрезультат")
j=d.action(1040,1310,500,86,"Опубликовать валидные товары\nи сохранить результаты")
m3=d.merge(x,1450)
k=d.action(x,1540,500,90,"Зафиксировать время, вызовы LLM,\nтокены, стоимость (если известна)\nи ошибки")
d.circle(x,1655,True)
d.arrow([(x,58),top(a)]);down(d,a,b);down(d,b,c)
down(d,c,auto);d.label(690,463,"[нет]","lm")
d.arrow([right(c),(1195,390),(1195,940),right(m2)]);d.label(1100,372,"[да]")
down(d,auto,e)
down(d,e,f);d.label(690,716,"[да]","lm")
d.arrow([left(e),(310,650),(310,850),left(m1)]);d.label(386,632,"[нет]")
down(d,f,m1);down(d,m1,m2);down(d,m2,g);down(d,g,h)
d.arrow([left(h),(305,1170),top(i)]);d.label(370,1152,"[нет]")
d.arrow([right(h),(1040,1170),top(j)]);d.label(975,1152,"[да]")
d.arrow([bottom(i),(305,1450),left(m3)])
d.arrow([bottom(j),(1040,1450),right(m3)])
down(d,m3,k);d.arrow([bottom(k),(x,1640)])
d.save("lab3_to_be")

# 4. ER: cardinalities are shown at each end of a relationship.
d=Diagram(1510,1190)
def entity(x,y,w,title,rows):
    rowh=32; h=48+rowh*len(rows)+16
    d.rect(x+w/2,y+h/2,w,h)
    d.line([(x,y+48),(x+w,y+48)])
    d.text(x+w/2,y+24,title,size=21,bold=True)
    for n,row in enumerate(rows):
        d.text(x+12,y+56+n*rowh,row,size=18,anchor="lt")
    return (x,y,w,h)

src=entity(60,55,330,"CatalogSource",["PK id","format, connection_ref"])
sch=entity(530,55,330,"SchemaVersion",["PK id","FK source_id","fingerprint, created_at"])
fld=entity(1000,55,400,"SourceAttribute",["PK id","FK schema_id","path, data_type, samples"])
run=entity(60,370,350,"ImportRun",["PK id","FK source_id","FK schema_id (nullable)","target_model_version","status, config_version","started_at, finished_at","duration_ms, llm_calls","tokens, cost"])
mp=entity(530,370,430,"Mapping",["PK id","FK source_attr_id","FK target_attr_id (nullable)","FK run_id","method, score, status","rule_version, normalization_version","reviewer_id","FK reused_from_mapping_id (nullable)"])
tar=entity(1080,385,320,"TargetAttribute",["PK id","code, model_version","type, unit, required"])
prod=entity(60,840,350,"NormalizedProduct",["PK id","FK run_id","source_product_id, status"])
val=entity(530,840,430,"ProductValue",["PK id","FK product_id","FK mapping_id","raw_value, normalized_value","status, error_code"])
err=entity(1030,840,370,"ImportError",["PK id","FK run_id","FK product_id (nullable)","FK source_attr_id (nullable)","level, code, message"])
def rel(points,l1,l2):
    d.line(points)
    for (x,y,t) in [l1,l2]: d.label(x,y,t)
rel([(390,115),(530,115)],(409,97,"1"),(502,97,"0..*"))
rel([(180,183),(180,370)],(194,199,"1"),(207,353,"0..*"))
rel([(860,115),(1000,115)],(879,97,"1"),(972,97,"0..*"))
rel([(600,215),(600,300),(345,300),(345,370)],(626,231,"0..1"),(372,353,"0..*"))
rel([(1070,215),(1070,310),(785,310),(785,370)],(1085,231,"1"),(813,353,"0..*"))
rel([(410,500),(530,500)],(429,482,"1"),(502,482,"0..*"))
rel([(1080,480),(960,480)],(1047,462,"0..1"),(988,462,"0..*"))
rel([(960,410),(1005,410),(1005,345),(890,345),(890,370)],(980,392,"0..*"),(858,357,"0..1"))
rel([(225,690),(225,840)],(240,707,"1"),(252,823,"0..*"))
rel([(410,925),(530,925)],(429,907,"1"),(502,907,"0..*"))
rel([(745,690),(745,840)],(760,707,"1"),(772,823,"0..*"))
# Cross the vertical Mapping-ProductValue link with no junction.
rel([(350,690),(350,760),(1100,760),(1100,840)],(365,707,"1"),(1128,823,"0..*"))
# Small gap at crossing makes the lack of a junction explicit.
d.d.rectangle((*pt((738,756)),*pt((752,764))),fill=WHITE)
d.line([(745,750),(745,770)])
rel([(1330,215),(1330,265),(1460,265),(1460,795),(1330,795),(1330,840)],(1358,231,"0..1"),(1358,823,"0..*"))
rel([(275,1000),(275,1105),(1180,1105),(1180,1064)],(303,1017,"0..1"),(1208,1081,"0..*"))
d.save("lab3_er")

# 5. Component dependencies: dashed lines with open arrowheads.
d=Diagram(1600,1300)
d.rect(800,620,1510,1000)
d.text(65,145,"Подсистема интеграции",size=23,bold=True,anchor="lt")
def comp(x,y,w,h,t,external=False):
    d.rect(x,y,w,h)
    if external: d.text(x,y,t,size=20)
    else:
        d.text(x,y-h/2+17,"«component»",size=16)
        d.text(x,y+10,t,size=20)
    return (x,y,w,h)
op=comp(460,50,360,64,"Оператор / разработчик",True)
consumer=comp(1110,50,350,64,"Онлайн-консультант",True)
api=comp(780,245,360,92,"API и авторизация")
coord=comp(780,410,360,92,"Координатор импорта")
adapt=comp(255,620,300,100,"Адаптеры и\nпрофилирование")
match=comp(750,620,310,100,"Каскад\nсопоставления")
norm=comp(1250,620,330,100,"Нормализация\nи валидация")
gate=comp(410,835,340,130,"Шлюз LLM\nлимиты, тайм-ауты,\nфильтрация контекста")
repo=comp(780,1000,430,100,"Слой хранения и аудита")
source=comp(180,1215,290,80,"Внешний каталог\nAPI или файл",True)
llm=comp(520,1215,300,80,"Внешняя LLM\n(необязательная)",True)
db=comp(900,1215,280,80,"PostgreSQL",True)
def dep(p):d.arrow(p,dashed=True)
dep([bottom(op),(460,165),(680,165),(680,199)])
dep([bottom(consumer),(1110,165),(880,165),(880,199)])
dep([bottom(api),top(coord)])
dep([left(coord),(255,410),top(adapt)])
dep([(750,456),(750,570)])
dep([right(coord),(1250,410),top(norm)])
dep([(855,456),(855,500),(1015,500),(1015,970),(995,970)])
dep([right(api),(1515,245),(1515,1090),(920,1090),(920,1050)])
dep([left(adapt),(80,620),(80,1150),(180,1150),top(source)])
dep([left(match),(440,620),(440,770)])
dep([bottom(match),(750,950)])
dep([bottom(norm),(1250,1020),(995,1020)])
dep([bottom(gate),(410,1138),(520,1138),top(llm)])
dep([(780,1050),(780,1155),(900,1155),top(db)])
d.save("lab3_components")

# 6. Sequence diagram. Solid filled = synchronous call, solid open = asynchronous
# notification, dashed open = reply. All messages are horizontal.
d=Diagram(1920,2760)
names=["Оператор","API","Координатор","Адаптер","Сопоставление","Хранилище","Нормализация"]
xs=[130,390,650,910,1170,1430,1790]
for x0,name in zip(xs,names):
    d.rect(x0,62,220,56)
    d.text(x0,62,name,size=19)
    d.line([(x0,90),(x0,2720)],dashed=True,width=1)

messages=[]
def msg(i,j,y,t,kind="filled",reply=False):
    d.arrow([(xs[i],y),(xs[j],y)],kind=kind,dashed=reply)
    d.text((xs[i]+xs[j])/2,y-14,t,size=19,anchor="mb",bg=True)
    messages.append(f"{names[i]} -> {names[j]}: {t.replace(chr(10),' ')}")
def frame(x1,y1,x2,y2,tag,guard=""):
    d.line([(x1,y1),(x2,y1),(x2,y2),(x1,y2),(x1,y1)],width=1)
    tab=[(x1,y1),(x1+108,y1),(x1+108,y1+16),(x1+96,y1+28),(x1,y1+28)]
    d.d.polygon([pt(p) for p in tab],fill=WHITE)
    d.d.line([pt(p) for p in tab+[tab[0]]],fill=BLACK,width=S)
    d.text(x1+50,y1+14,tag,size=17,bold=True)
    if guard:d.text(x1+125,y1+16,guard,size=17,anchor="lm",bg=True)
msg(0,1,160,"POST /imports")
msg(1,2,235,"Регистрация запуска")
msg(2,5,310,"Создать ImportRun (schema_id = NULL)")
msg(5,2,385,"run_id",kind="open",reply=True)
msg(2,1,460,"run_id",kind="open",reply=True)
msg(1,2,535,"Поставить в очередь",kind="open")
msg(1,0,610,"202 Accepted + run_id",kind="open",reply=True)
# An optional early status request, before matching results exist.
frame(35,650,1545,1000,"opt","[кандидаты ещё не готовы]")
msg(0,1,730,"GET /imports/{id}")
msg(1,5,790,"Прочитать статус ImportRun")
msg(5,1,870,"Текущий статус запуска",kind="open",reply=True)
msg(1,0,950,"Только статус\n(без кандидатов)",kind="open",reply=True)
msg(2,3,1075,"Чтение и\nпрофилирование")
msg(3,2,1150,"Схема, данные",kind="open",reply=True)
msg(2,5,1225,"Сохранить SchemaVersion и SourceAttribute;\nустановить schema_id в ImportRun")
msg(5,2,1300,"Сохранено",kind="open",reply=True)
msg(2,4,1375,"Сопоставить атрибуты")
msg(4,5,1450,"Сохранить\nкандидатов")
msg(5,4,1525,"Сохранено",kind="open",reply=True)
msg(4,2,1600,"Есть спорные поля",kind="open",reply=True)
frame(35,1640,1545,2260,"loop","[есть спорные поля]")
msg(0,1,1725,"GET /imports/{id}")
msg(1,5,1800,"Прочитать статус и кандидатов")
msg(5,1,1875,"Статус и кандидаты",kind="open",reply=True)
msg(1,0,1950,"Статус и кандидаты",kind="open",reply=True)
msg(0,1,2025,"PATCH /mappings/{id}")
msg(1,5,2100,"Сохранить решение оператора")
msg(5,1,2175,"Сохранено",kind="open",reply=True)
msg(1,0,2235,"Решение принято",kind="open",reply=True)
# After resolving the current candidate set, the API notifies the coordinator.
msg(1,2,2345,"Продолжить импорт",kind="open")
msg(2,6,2420,"Нормализовать и валидировать")
msg(6,5,2495,"Сохранить результаты")
msg(5,6,2545,"Сохранено",kind="open",reply=True)
msg(6,2,2595,"Результаты обработки",kind="open",reply=True)
msg(2,5,2655,"Сохранить метрики, завершить ImportRun")
msg(5,2,2705,"Сохранено",kind="open",reply=True)
d.save("lab3_sequence")
(BASE/"lab3_sequence.txt").write_text("\n".join(messages)+"\n",encoding="utf-8")
