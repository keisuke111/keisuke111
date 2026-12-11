"""プロフィール用の猫の部屋 cat-room.svg を描き直す。

猫の過ごし方はランダムで、昨日と今日のコントリビューション数が多いほど活発になりやすい。
昼夜は日本時間で変わる。
手元で試すとき: CONTRIBUTIONS=12 HOUR=21 python3 scripts/cat_room.py
"""
import json
import os
import random
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw

S, W, H = 2 / 3, 134, 100


PAL = {'k': '#2e2a2c', 'g': '#8a8380', 'd': '#59534f', 'p': '#d2a987', 'w': '#f6f3ee', 'n': '#dd8f95', 'e': '#c2d06a', 'r': '#e86a6a', 'o': '#ffb3a7'}

# 猫のドット絵（1 文字 = 1 ドット）

SLEEP = [
    '..k..k.........',
    '.kgkkgk.kkkk...',
    '.kggggkkgddgk..',
    'kgggpggkgpddgk.',
    'kkkgkkgkggpgdgk',
    'kpwwnwwkgggddgk',
    '.kwwwwkkdddddgk',
    '..kkkkdddgdddk.',
    '......kkkkkkk..',
]

BACK = [
    '.k.....k.....',
    'kgk...kgk....',
    'kggkkkggk....',
    'kgdgdgdgk....',
    'kggdgdggk....',
    '.kgggggk.....',
    '.kggdggk.....',
    'kgpggdggk....',
    'kppgddggk....',
    'ggggddgggk...',
    'ggggdggpgk...',
    'gggggggpgk.kk',
    '.kgggggggkkdk',
    '..kwkkkwkddgk',
    '...k...kkkkk.',
]

SIT = [
    '..k..k........',
    '.kgkkgk.......',
    '.kggggk.......',
    'kgegpggk......',
    'nwwggdgk......',
    'kwwwgggk......',
    '.kwwwggkk.....',
    '.kwwggdggk....',
    '.kwwgpddggk...',
    '.kwgggddggk...',
    '.kgkgggggpgk..',
    '.kwkwggggggkkk',
    '.kwkwkgggkdddk',
    '..k.k.kkkkkkk.',
]

GROOM1 = [
    '..k..k........',
    '.kgkkgk.......',
    '.kggggk.......',
    'kgkgpggk......',
    'nkkkgdgk......',
    'kwwwkggk......',
    '.kkkgkggkk....',
    '.kwwggdggk....',
    '.kwwgpddggk...',
    '.kwgggddggk...',
    '.kgkgggggpgk..',
    '.kwkwggggggkkk',
    '.kwkwkgggkdddk',
    '..k.k.kkkkkkk.',
]

GROOM2 = [
    '..k..k........',
    '.kgkkgk.......',
    '.kggggk.......',
    'kkkkpggk......',
    'kwwwkdgk......',
    'nkkgkggk......',
    '.kwkgkggkk....',
    '.kwwggdggk....',
    '.kwwgpddggk...',
    '.kwgggddggk...',
    '.kgkgggggpgk..',
    '.kwkwggggggkkk',
    '.kwkwkgggkdddk',
    '..k.k.kkkkkkk.',
]

LOUNGE = [
    '..k..k..............',
    '.kgkkgk.............',
    '.kggggk..kkkkkk.....',
    'kgegpggkkggdggdkk...',
    'nwwgggkggpddggddgk..',
    'kwwwgkwgppgddggdggk.',
    '.kwwwwwwggggggggggk.',
    'kkkwwwwwwwggdddddddk',
    'kwwkkkkwnwkkddgddgdk',
    '.kk....kkk..kkkkkkk.',
]

BELLY = [
    '.........ww..ww...',
    '........kwnkkwnk..',
    '..k..k..kgk..kgk..',
    '.kgkkgk.kgkkkkgk..',
    '.kggggkkgwwwwwwgk.',
    'kggpgggkwwwwwwwggk',
    'kkkggkkkwwwwwwggdk',
    'kpwwnwwkggggggkddk',
    '.kwwwwk.kkkkkkkkk.',
    '..kkkk............',
]

EAT = [
    '..............kk.',
    '.............kdgk',
    '.......kkkk..kgk.',
    '.....kkggdgkkgk..',
    '..k.kggpddggggk..',
    '.kgkgkppgddgggk..',
    'kgggggkgggggggk..',
    'kgkgpggkggggdgk..',
    'nwwggggkwkkkwk...',
    '.kwwwkkwk...wk...',
    '..kkk..k....k....',
]

EAT2 = [
    '..............kk.',
    '.............kdgk',
    '.......kkkk..kgk.',
    '.....kkggdgkkgk..',
    '..k.kggpddggggk..',
    '.kgkgkppgddgggk..',
    'kgggggkgggggggk..',
    'kgggpggkggggdgk..',
    'kkkgggggwkkkwk...',
    'nwwwwkkwk...wk...',
    '.kkkk..k....k....',
]

WALK1 = [
    '..k..k.........kk.',
    '.kgkkgk.......kdgk',
    '.kggggk.......kgk.',
    'kgegpggkkkkkkkgk..',
    'nwwgggggdggdggk...',
    'kwwwggpddggddgk...',
    '.kkwwgppggggggk...',
    '...kwwwwwwwwggk...',
    '...kgkkgkkkkgkgk..',
    '..kwk..kwk.kwk.kwk',
    '..kk....kk.kk...kk',
]

WALK2 = [
    '..k..k.........kk.',
    '.kgkkgk.......kdgk',
    '.kggggk.......kgk.',
    'kgegpggkkkkkkkgk..',
    'nwwgggggdggdggk...',
    'kwwwggpddggddgk...',
    '.kkwwgppggggggk...',
    '...kwwwwwwwwggk...',
    '....kgkgk..kggk...',
    '....kwkwk...kwwk..',
    '.....k.k.....kk...',
]

PLAY1 = [
    '....................kk.',
    '...................kdgk',
    '........k..k.......kgk.',
    '.......kgkkgkkkkk..kgk.',
    '.......kggggkggdgkkgk..',
    '......kgegpggpddggggk..',
    '.kk...nwwggdgppgddggk..',
    'krok.kkkwwgggkggggdgk..',
    'korkkwwgwwwkkwwkkkwwk..',
    '.kk..kkkkkk...k....k...',
]

PLAY2 = [
    '....................kk.',
    '...................kdgk',
    '........k..k.......kgk.',
    '.......kgkkgkkkkk..kgk.',
    '.......kggggkggdgkkgk..',
    '...kk.kgegpggpddggggk..',
    '.kkkwwkwwggdgppgddggk..',
    'korkkkgkwwgggkggggdgk..',
    'krok...kwwwkkwwkkkwwk..',
    '.kk.....kkk...k....k...',
]

HEAD = [
    '..k..k..',
    '.kgkkgk.',
    '.kggggk.',
    'kgegpggk',
    'nwwggdgk',
    'kwwwgggk',
    '.kwwwggk',
]

Z = '<path d="M0 0h3v1h-1v1h2v1h-3v-1h1v-1h-2z" fill="#cfd0ea"/>'

CSS = """text{font-family:ui-monospace,SFMono-Regular,monospace;fill:#fff}
.f1{animation:a 2.4s steps(1) infinite}.f2{opacity:0;animation:b 2.4s steps(1) infinite}
@keyframes a{50%{opacity:0}}@keyframes b{50%{opacity:1}}
.s{animation:s 9s steps(90) infinite}@keyframes s{from{transform:translate(0,20px)}to{transform:translate(0,112px)}}
.z{opacity:0;animation:z 3.6s steps(6) infinite}@keyframes z{0%{opacity:1}90%{opacity:1;transform:translate(6px,-9px)}100%{opacity:0}}.f1.q,.f2.q{animation-duration:.8s}
.stroll{animation:st 6s linear infinite}@keyframes st{0%,100%{transform:translate(14px,0)}50%{transform:translate(-22px,0)}}
.to-left{animation:tl 6s steps(1) infinite}@keyframes tl{50%{opacity:0}}
.to-right{opacity:0;animation:tr 6s steps(1) infinite}@keyframes tr{50%{opacity:1}}"""

def new(w=48,h=40): im=Image.new("RGBA",(w,h)); return im,ImageDraw.Draw(im)

def rects(im):
    s=""; px=im.load(); w,h=im.size
    for y in range(h):
        x=0
        while x<w:
            c=px[x,y]; n=1
            while x+n<w and px[x+n,y]==c: n+=1
            if c[3]: s+=f'<rect x="{x}" y="{y}" width="{n}" height="1" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>'
            x+=n
    return s

def P(u,v,z=0): return ((100+u-v)*S, (50+(u+v)/2-z)*S)

def poly(d,pts,c): d.polygon([P(*p) for p in pts],fill=c,outline=c)

def box(d,u0,u1,v0,v1,z0,z1,top,left,right):
    poly(d,[(u0,v1,z0),(u1,v1,z0),(u1,v1,z1),(u0,v1,z1)],left)
    poly(d,[(u1,v0,z0),(u1,v1,z0),(u1,v1,z1),(u1,v0,z1)],right)
    poly(d,[(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)],top)

def lw(v0,v1,z0,z1): return [(0,v0,z0),(0,v1,z0),(0,v1,z1),(0,v0,z1)]

def blob(d,u,v,z,dx,dy,rx,ry,c):
    x,y=P(u,v,z); x+=dx*S; y+=dy*S; d.ellipse((x-rx*S,y-ry*S,x+rx*S,y+ry*S),fill=c)

def room(day):
    im,d=new(W,H)
    wl,wr,edge=("#e6d5bd","#d4c0a6","#f3e7d3") if day else ("#4a4670","#3b385c","#6b668f")
    poly(d,lw(0,90,0,45),wl); poly(d,[(0,0,0),(90,0,0),(90,0,45),(0,0,45)],wr)
    box(d,-3,0,0,90,-5,45,edge,wr,wr); box(d,0,90,-3,0,-5,45,edge,wr,wr)
    floor,line=("#c08c5e","#ab7a4f") if day else ("#8a5f3e","#76502f")
    poly(d,[(0,0,0),(90,0,0),(90,90,0),(0,90,0)],floor)
    for v in range(10,90,10): d.line([P(0,v),P(90,v)],fill=line)
    box(d,0,90,90,93,-5,0,"#a87a52","#5c3d27","#5c3d27"); box(d,90,93,0,93,-5,0,"#a87a52","#4d3320","#4d3320")
    poly(d,lw(30,68,13,41),"#fbf6ea" if day else "#e8dcc4"); poly(d,lw(33,65,16,38),"#8fd0f2" if day else "#141a38")
    if day:
        blob(d,0,40,33,0,0,3,3,"#ffd34d")
        for a,b,r in ((-3,0,3),(1,-2,4),(5,0,3)): blob(d,0,56,25,a,b,r,r-1,"#ffffff")
    else:
        blob(d,0,40,33,0,0,3,3,"#ffe9a8"); blob(d,0,40,33,-2,-1,3,3,"#141a38")
    d.line([P(0,49,16),P(0,49,38)],fill="#e8dcc4",width=2); d.line([P(0,33,27),P(0,65,27)],fill="#e8dcc4",width=2)
    box(d,0,8,29,69,11,14,"#d9c8a2","#a8966f","#b9a77e")
    box(d,32,56,0,7,29,31,"#b98354","#8a5f3e","#70492f")
    box(d,35,41,1,6,31,36,"#d97f5c","#c4694a","#a5543a")
    for a,b in ((0,-3),(-4,0),(4,0),(0,1),(-2,-5),(3,-4)): blob(d,38,4,40,a,b,2,2,"#5d9a6a")
    for i,c in enumerate(("#e0a458","#6aa6c8","#c96f7f")): box(d,45+i*3,47+i*3,1,6,31,39-i,c,c,"#4a3050")
    x,y=P(50,54); d.ellipse((x-34*S,y-17*S,x+34*S,y+17*S),fill="#8f4a63"); d.ellipse((x-26*S,y-13*S,x+26*S,y+13*S),fill="#b0607a")
    for u,v in ((46,1),(84,1),(46,22),(84,22)): box(d,u,u+3,v,v+3,0,18,"#8a5f3e","#8a5f3e","#70492f")
    box(d,44,88,0,26,18,21,"#c99262","#a06f47","#8a5f3e")
    box(d,62,68,6,10,21,25,"#2b2940","#1d1b2a","#15131f")
    box(d,52,78,5,8,24,42,"#34324a","#1d1b2a","#15131f")
    poly(d,[(54,8,26),(76,8,26),(76,8,40),(54,8,40)],"#101828")
    for z,a,b,c in ((37,56,62,"#7ee787"),(37,64,73,"#c9d1d9"),(34,59,70,"#79c0ff"),(31,59,63,"#ff7b72"),(31,65,74,"#c9d1d9"),(28,56,61,"#d2a8ff")):
        d.line([P(a,8,z),P(b,8,z)],fill=c)
    box(d,54,74,14,21,21,22,"#d8d5e6","#a9a6bd","#928fa8")
    box(d,80,84,16,20,21,26,"#f4f2fa","#d8d5e6","#bcb9cf")
    box(d,4,14,76,86,0,9,"#d97f5c","#c4694a","#a5543a")
    for a,b in ((0,-5),(-6,0),(6,-1),(0,2),(-4,-7),(5,-7),(0,-10)): blob(d,9,81,16,a,b,4,3,"#4f8a5c" if b>-5 else "#68a876")
    return im

def box_back():  u,v=(74,38); im,d=new(W,H); box(d,u,u+16,v,v+16,0,1,"#7a5530","#7a5530","#7a5530"); poly(d,[(u,v,0),(u+16,v,0),(u+16,v,10),(u,v,10)],"#a57b4a"); poly(d,[(u,v,0),(u,v+16,0),(u,v+16,10),(u,v,10)],"#8f6a3f"); return im

def box_front(): u,v=(74,38); im,d=new(W,H); poly(d,[(u,v+16,0),(u+16,v+16,0),(u+16,v+16,10),(u,v+16,10)],"#cd9f66"); poly(d,[(u+16,v,0),(u+16,v+16,0),(u+16,v+16,10),(u+16,v,10)],"#b3854f"); d.line([P(u,v+16,10),P(u+16,v+16,10),P(u+16,v,10)],fill="#e4bd86",width=2); return im

def spr(rows,flip=False):
    w=max(map(len,rows)); rows=[r.ljust(w,'.') for r in rows]
    if flip: rows=[r[::-1] for r in rows]
    s=""
    for y,r in enumerate(rows):
        x=0
        while x<w:
            n=1
            while x+n<w and r[x+n]==r[x]: n+=1
            if r[x]!='.': s+=f'<rect x="{x}" y="{y}" width="{n}" height="1" fill="{PAL[r[x]]}"/>'
            x+=n
    return s,w,len(rows)

def breathe(rows,i): return rows[:i]+[rows[i]]+rows[i:]

def at(u,v,z,w,h): x,y=P(u,v,z); return round(x-w/2),round(y-h+1)

def put(a,b,u,v,z,cls="",flip=False):
    s1,w,h=spr(a,flip); s2,w2,h2=spr(b,flip)
    x,y=at(u,v,z,w,h)
    return f'<g transform="translate({x} {y})"><g class="f1{cls}">{s1}</g><g class="f2{cls}" transform="translate(0 {h-h2})">{s2}</g></g>'

def zzz(u,v,z): x,y=P(u,v,z); return "".join(f'<g transform="translate({round(x)} {round(y)})"><g class="z" style="animation-delay:{k*1.2}s">{Z}</g></g>' for k in range(3))

def furniture(day):
    im=room(day); d=ImageDraw.Draw(im)
    def disc(u,v,rx,ry,c,o=None,dy=0):
        x,y=P(u,v); d.ellipse((x-rx*S,y-ry*S+dy,x+rx*S,y+ry*S+dy),fill=c,outline=o)
    disc(17,46,15,8,"#5b8f9c","#3d6670"); disc(17,46,9,4,"#e9dcc0")
    box(d,4,28,4,28,0,3,"#e3d3b2","#b9a47c","#a89370"); box(d,10,15,10,15,3,30,"#cdb48a","#b09569","#987f58")
    box(d,10,30,10,30,15,18,"#7fb0bd","#5b8f9c","#4d7c88"); box(d,2,24,2,24,30,33,"#7fb0bd","#5b8f9c","#4d7c88")
    disc(66,80,7,4,"#d96c6c","#3a2a30"); disc(78,80,7,4,"#6c9ed9","#3a2a30")
    box(d,24,40,76,84,0,3,"#c9a06a","#9c7848","#856438")
    return im

def activities():
    """猫の過ごし方の一覧。気分ごとに分ける。"""
    x, y = at(82, 46, 8, 8, 7)
    y += 2
    head, _, _ = spr(HEAD)
    return {
        "寝る": {
            "机の上": put(SLEEP, breathe(SLEEP, 6), 64, 17, 22) + zzz(56, 17, 32),
            "へそ天": put(BELLY, breathe(BELLY, 5), 50, 56, 0) + zzz(44, 56, 10),
            "ベッド": put(SLEEP, breathe(SLEEP, 6), 17, 47, 2, flip=True) + zzz(20, 44, 12),
        },
        "くつろぐ": {
            "ラグ": put(LOUNGE, breathe(LOUNGE, 6), 50, 56, 0),
            "顔を洗う": put(GROOM1, GROOM2, 46, 60, 0, " q"),
            "ごはん": put(EAT, EAT2, 70, 74, 0, " q"),
            "箱": f'<g transform="translate({x} {y})">{head}</g>',
        },
        "遊ぶ": {
            "タワー": put(SIT, SIT, 15, 15, 33, flip=True),
            "窓辺": put(BACK, BACK, 5, 50, 14),
            "毛糸": put(PLAY1, PLAY2, 44, 66, 0, " q"),
            "おさんぽ": f'<g class="stroll"><g class="to-left">{put(WALK1, WALK2, 52, 68, 0, " q")}</g>'
                       f'<g class="to-right">{put(WALK1, WALK2, 52, 68, 0, " q", flip=True)}</g></g>',
        },
    }


# 件数ごとの、気分の出やすさ（寝る, くつろぐ, 遊ぶ）
WEIGHTS = [(70, 20, 10), (25, 50, 25), (10, 30, 60)]


def acts(level, count=4):
    """件数に応じた出やすさで、重複なく count 個選ぶ。"""
    pool = {mood: list(items.items()) for mood, items in activities().items()}
    weight = dict(zip(pool, WEIGHTS[level]))
    chosen = []
    for _ in range(count):
        moods = [m for m in pool if pool[m]]
        mood = random.choices(moods, [weight[m] for m in moods])[0]
        name, drawing = pool[mood].pop(random.randrange(len(pool[mood])))
        print(f"{mood}: {name}")
        chosen.append(drawing)
    return chosen


def svg_of(level,day,sec=6):
    a=acts(level); n=len(a)
    css=f'.act{{opacity:0;animation:k {n*sec}s steps(1) infinite}}@keyframes k{{0%{{opacity:1}}{100/n:.3f}%{{opacity:0}}100%{{opacity:0}}}}'
    snow=""
    if not day:
        win=" ".join(f"{x},{y}" for x,y in (P(0,33,16),P(0,65,16),P(0,65,38),P(0,33,38)))
        snow=f'<clipPath id="w"><polygon points="{win}"/></clipPath><g clip-path="url(#w)">'+"".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#fff"/>' for x,y in ((25,42),(29,34),(33,40),(37,28),(41,33)))+'</g>'
    body=rects(furniture(day))+snow+BOXB+"".join(f'<g class="act" style="animation-delay:{k*sec}s">{g}</g>' for k,g in enumerate(a))+BOXF
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="804" height="600" viewBox="0 0 804 600"><style>{CSS}{css}</style>'
            f'<rect width="804" height="600" fill="{"#bfe0f0" if day else "#1c1a2e"}"/><g transform="scale(6)" shape-rendering="crispEdges">{body}</g></svg>')

def contributions(login, token):
    """昨日と今日（日本時間の日付）のコントリビューション数を返す。"""
    jst = timezone(timedelta(hours=9))
    now = datetime.now(jst)
    days = {(now - timedelta(days=n)).date().isoformat() for n in (0, 1)}
    query = """query($login:String!,$from:DateTime!,$to:DateTime!){
      user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{
        weeks{contributionDays{date contributionCount}}}}}}"""
    variables = {"login": login, "from": (now - timedelta(days=3)).isoformat(), "to": now.isoformat()}
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    # 取得に失敗したら例外で止めて、前の画像を残す
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return sum(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["date"] in days)


def main():
    count = os.environ.get("CONTRIBUTIONS")
    count = int(count) if count else contributions(os.environ["GITHUB_REPOSITORY_OWNER"], os.environ["GITHUB_TOKEN"])
    hour = os.environ.get("HOUR")
    hour = int(hour) if hour else datetime.now(timezone(timedelta(hours=9))).hour
    level = 0 if count == 0 else 1 if count < 8 else 2
    Path("cat-room.svg").write_text(svg_of(level, 6 <= hour < 18))
    print(f"contributions={count} level={level} hour={hour}")


BOXB, BOXF = rects(box_back()), rects(box_front())

if __name__ == "__main__":
    main()
