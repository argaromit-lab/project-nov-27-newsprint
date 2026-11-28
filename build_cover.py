"""Original readable cover; coordinates are on a 2048px Chromium master.

stories.json retains the complete research archive. issue.json chooses the
printed edition. Nothing in this renderer fetches external artwork or news.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
from html import escape
import json
import math
from pathlib import Path
import zipfile
from PIL import Image
from playwright.sync_api import sync_playwright
from make_artwork import Drawing, load_ledger, browser_path, measure, PAPER, INK, RULE, NAVY, WHITE, GOLD

ROOT=Path(__file__).resolve().parent
FLOOR=26
MUTED="#39444B"
BANDS={"N AMERICA":"#285573","LAT AMERICA":"#425E30","N AFRICA":"#805427",
       "SUBSAHARA":"#644927","EUROPE":"#34686A","MID EAST":"#A43732",
       "S ASIA":"#665187","E ASIA":"#82441E","SE ASIA":"#386051","OCEANIA":"#226049"}
NAMES={"OFFICIAL":"OFFICIAL","OFFICIALS":"ON RECORD","REPORTED":"REPORTED","FORECAST":"FORECAST","CLAIM":"CLAIM"}
# Concise factual copy, never a fabricated time series or a quote invented for art.
ARTICLES={
 5:{"head":["Sudan: rights group","reports 14 killed"],"why":["12 in East Darfur; two in West Kordofan.","Observatory attributes attacks to RSF."],"source":"Anadolu / Observatory","callout":"14","label":"12 DARFUR + 2 KORDOFAN","field":"Conflict"},
 1:{"head":["NZ coalition","one seat short"],"why":["65 of 130 seats; 66 needed.","Final count denies a majority."],"source":"NZ Electoral Commission","callout":"65 / 130","label":"66 NEEDED","field":"Elections"},
 2:{"head":["US stocks rally","in half-day trade"],"why":["S&P +1.60%; Nasdaq +2.31%.","Gains end a shortened week."],"source":"Reuters / NYSE","callout":"+1.60%","label":"S&P 500 AT CLOSE","field":"Markets"},
 3:{"head":["Iran says tanker","hit Hormuz mine"],"why":["Ship and incident unconfirmed."],"source":"Reuters / JPost","callout":"CLAIM","label":"IRGC ACCOUNT","field":"Shipping"},
 4:{"head":["China’s CSI 300","jumps 4.2%"],"why":["Beijing’s pledge lifts stocks."],"source":"Reuters","callout":"+4.2%","label":"CSI 300 CLOSE","field":"Markets"},
 6:{"head":["Zelenskyy disputes","Trump’s Putin line"],"why":["Challenges Trump’s description."],"source":"AP / BBC","callout":"‘FRIEND’","label":"TRUMP’S WORDS","field":"Diplomacy"},
 7:{"head":["Tokyo core CPI","rises to 2.9%"],"why":["Year-on-year; 16-month high."],"source":"Reuters / stats","callout":"2.9%","label":"CPI · YEAR ON YEAR","field":"Inflation"},
 8:{"head":["Sensex loses","990 points"],"why":["Nifty falls 277; shares retreat."],"source":"NDTV","callout":"−990","label":"SENSEX POINTS","field":"Markets"},
 9:{"head":["Six fishers","return North"],"why":["One of seven chooses to stay."],"source":"Yonhap","callout":"6 + 1","label":"RETURN / STAY","field":"Migration"},
 10:{"head":["North Melbourne","win third AFLW flag"],"why":["44–18 seals third straight title."],"source":"AFL","callout":"44–18","label":"AFLW GRAND FINAL","field":"Sport"},
 11:{"head":["Antonelli fastest","in Qatar practice"],"why":["Russell +0.507s; FP1, not race."],"source":"Formula 1","callout":"0.507s","label":"FP1 GAP","field":"Motorsport"},
}
BRIEFS=[
 {"source_id":12,"head":"Serbia students nominate Saičić","why":"27 Dec vote ahead.","source":"Al Jazeera","field":"Elections"},
 {"source_id":13,"head":"ACCC warns on AI shopping","why":"Check sellers and advice.","source":"ACCC","field":"Consumer affairs"},
 {"source_id":14,"head":"Taiwan: 13.28% GDP forecast","why":"AI lifts growth outlook.","source":"Reuters","field":"Economy"},
 {"source_id":15,"head":"Germany approves €556bn budget","why":"2027 spending cleared.","source":"DW","field":"Fiscal policy"},
 {"source_id":16,"head":"OPEC+: Q1 targets may hold","why":"Sunday decision pending.","source":"Reuters","field":"Energy"},
 {"source_id":18,"head":"UN: Costa Rica should admit Albanese","why":"Contests earlier ban.","source":"UN News","field":"Human rights"},
 {"source_id":19,"head":"Sources: Air Force cloud breached","why":"Intrusion newly disclosed.","source":"Reuters","field":"Cybersecurity"},
 {"source_id":26,"head":"Sara Duterte rules out resignation","why":"Stays ahead of verdict.","source":"Reuters","field":"Politics"},
 {"source_id":32,"head":"Niger ministry: 13 soldiers killed","why":"Toll for Thursday attack.","source":"Reuters","field":"Conflict"},
 {"source_id":36,"head":"Cairo crash: driver arrested","why":"Arrest follows earlier crash.","source":"allAfrica","field":"Justice"},
]

def band(s):
    if s['region']=='Americas':return 'N AMERICA' if s['lat']>20 else 'LAT AMERICA'
    if s['region']=='Africa':return 'N AFRICA' if s['lat']>23 else 'SUBSAHARA'
    if s['region']=='East Asia':return 'SE ASIA' if s['source_id'] in (26,31) else 'E ASIA'
    return {'Middle East':'MID EAST','South Asia':'S ASIA','Oceania':'OCEANIA','Europe':'EUROPE'}[s['region']]

def selected():
    ledger=load_ledger(ROOT/'stories.json');issue=json.loads((ROOT/'issue.json').read_text(encoding='utf-8'))
    originals={s['id']:s for s in ledger['stories']}
    ids=[5,1,2,3,4,6,7,8,9,10,11]+[s['source_id'] for s in BRIEFS]
    if issue['source_ids']!=ids or len(set(ids))!=21:raise ValueError('Selection ledger mismatch')
    stories=[dict(originals[sid],source_id=sid,id=i+1) for i,sid in enumerate(ids)]
    if len(set(band(s) for s in stories))!=10:raise ValueError('Ten geographic bands required')
    if issue['lead_source_id']!=5:raise ValueError('Editorial lead mismatch')
    return issue,stories

class Cover(Drawing):
    def text(self,x,y,value,size=26,color=INK,**kwargs):
        if size<FLOOR:raise ValueError(f'Below 13px final: {value}')
        super().text(x,y,value,size,color,**kwargs)

def text(d,x,y,value,size=26,color=INK,width=1968,owner='page',role='label',bold=False,serif=False,anchor='start'):
    left=x-width if anchor=='end' else x-width/2 if anchor=='middle' else x
    d.text(x,y,value,size,color,bold=bold,serif=serif,anchor=anchor,
           bounds=[left-6,y-size*1.12,width+12,size*1.5],owner=owner,role=role)

def line(d,y,x=40,width=1968,color=RULE):d.line([(x,y),(x+width,y)],color,1)

def shape(d,x,y,tag,color=INK):
    if tag=='CLAIM':
        d.raw(f'<polygon points="{x+12},{y} {x+24},{y+23} {x},{y+23}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    elif tag=='FORECAST':d.polygon([(x+12,y),(x+24,y+12),(x+12,y+24),(x,y+12)],color)
    elif tag=='OFFICIAL':d.rect(x+2,y+2,20,20,color)
    elif tag=='OFFICIALS':d.circle(x+12,y+12,10,'none',color,2.5)
    else:d.circle(x+12,y+12,9,color)

def status(d,x,y,w,tag,source,owner,dark=False):
    ink=WHITE if dark else INK
    shape(d,x,y-21,tag,ink)
    text(d,x+34,y,NAMES[tag],26,ink,width=180,owner=owner,role='status',bold=True)
    text(d,x+w-2,y,source,26,ink,width=w-220,owner=owner,role='source',anchor='end')

def header(d,stories):
    line(d,18,color=INK)
    text(d,40,78,'THE DAY, DRAWN',68,bold=True,width=1100,role='brand')
    text(d,2008,48,'WORLD NEWS / FRIDAY EDITION',26,width=810,anchor='end')
    text(d,2008,85,'21 DATED STORIES · 10 REGIONS · 17 FIELDS',26,width=850,anchor='end')
    text(d,38,182,'FRIDAY, 27 NOVEMBER 2026',90,serif=True,bold=True,width=1972,role='date')
    text(d,40,234,'Match map pin numbers to stories. Numbers navigate; the largest frame is the lead.',27,role='guide')
    counts=Counter(band(s) for s in stories);x=40
    for name,color in BANDS.items():
        label=f'{name} {counts[name]}';w=math.ceil(measure(label,26,bold=True))+28
        d.rect(x,248,w,38,color)
        text(d,x+14,276,label,26,WHITE,bold=True,width=w-28,role='region')
        x+=w+10
    metrics=[('14','Sudan: group toll'),('65 / 130','NZ coalition seats'),('+1.60%','S&P 500 close'),
             ('+4.2%','CSI 300 close'),('2.9%','Tokyo core CPI'),('44–18','AFLW final')]
    d.rect(40,300,1968,70,NAVY)
    for i,(number,label) in enumerate(metrics):
        xx=54+i*328
        text(d,xx,328,number,30,GOLD,bold=True,width=300,role='metric')
        text(d,xx,360,label,26,WHITE,width=300)
    d.rect(40,378,1968,28,'#1C252E')
    for xx,value,ww in [(54,'UTC',80),(160,'01:00 NZ count',340),(630,'02:21 Seoul report',400),
                         (1110,'13:30 Hormuz report',430),(1625,'18:00 NYSE close',360)]:
        text(d,xx,400,value,26,GOLD if value=='UTC' else WHITE,width=ww,bold=True,role='utc')

def seat_chart(d,x,y,w):
    count=0
    for row,total in enumerate([18,22,26,30,34]):
        radius=42+row*18
        for n in range(total):
            angle=math.pi+math.pi*n/(total-1)
            d.circle(x+w/2+math.cos(angle)*radius,y+130+math.sin(angle)*radius,4.8,
                     GOLD if count<65 else '#648477')
            count+=1

def scene(d,s,x,y,w,h,variant):
    sid=s['source_id'];a=ARTICLES[sid];owner=f'story-{s["id"]}'
    bg='#4A1216' if sid==5 else '#0B3B2E' if sid in (1,9,10) else NAVY
    d.rect(x,y,w,h,bg,extra=f'data-art="{s["id"]}"')
    label=f'{s["id"]:02d}  '+('SUDAN' if sid==5 else s['place'].upper())
    if sid==3 and variant in ('H2','H3'):
        label=f'{s["id"]:02d}  UNCONFIRMED / HORMUZ'
        d.rect(x,y,w,40,INK,extra='data-claim-rail="true"')
    text(d,x+24,y+30,label,26,WHITE,bold=True,width=w-48,owner=owner,role='scene-label')
    if sid==5:
        text(d,x+28,y+145,'14',104,GOLD,bold=True,width=225,owner=owner,role='callout')
        text(d,x+28,y+194,'REPORTED DEATHS',26,WHITE,bold=True,width=330,owner=owner)
        for cx,cy,ww in [(x+w-360,y+100,100),(x+w-228,y+76,120),(x+w-108,y+110,80)]:
            d.polygon([(cx-ww/2,cy),(cx,cy-44),(cx+ww/2,cy)],'#D8A865')
            d.rect(cx-ww/2+6,cy,ww-12,65,'#E5C68F');d.rect(cx-8,cy+33,16,32,'#4A1216')
        text(d,x+w-390,y+194,'12 DARFUR + 2 KORDOFAN',26,WHITE,width=365,bold=True,owner=owner)
    elif sid==1:
        seat_chart(d,x+8,y+5,w-16)
        text(d,x+24,y+180,'65 / 130',46,GOLD,bold=True,width=w-48,owner=owner,role='callout')
        text(d,x+w-24,y+193,'66 NEEDED',26,WHITE,bold=True,width=190,anchor='end',owner=owner)
    elif sid==2:
        origin=x+139;scale=(w-190)/2.5
        for yy,value,name in [(y+56,1.60,'S&P'),(y+117,2.31,'Nasdaq')]:
            text(d,x+24,yy+21,name,26,WHITE,width=110,owner=owner)
            d.rect(origin,yy,value*scale,23,'#84C9AB')
            text(d,origin,yy+51,f'+{value:.2f}%',26,WHITE,width=160,owner=owner)
        d.line([(origin,y+183),(origin+2.5*scale,y+183)],'#94B3BD',1)
        text(d,origin,y+212,'0',26,WHITE,width=35,owner=owner)
        text(d,x+w-24,y+212,'+2.5%',26,WHITE,width=90,anchor='end',owner=owner)
    else:
        # Drawn signals each encode the story's subject, not an invented stock path.
        size=48 if sid in (3,6) else 54
        text(d,x+24,y+91,a['callout'],size,GOLD,bold=True,width=w-205,owner=owner,role='callout')
        rx=x+w-158;cy=y+71
        if sid==3:
            d.rect(rx+23,cy-17,28,23,WHITE);d.polygon([(rx,cy),(rx+133,cy),(rx+113,cy+25),(rx+18,cy+25)],WHITE)
            d.line([(rx-5,cy+33),(rx+138,cy+33)],'#76B9BE',2)
        elif sid==4:
            if variant=='H3':
                d.rect(rx+4,y+49,120*4.2/5,19,'#80BA9D')
                d.line([(rx+4,y+75),(rx+124,y+75)],WHITE,1)
                text(d,rx+4,y+100,'0',26,WHITE,width=28,owner=owner,role='axis')
                text(d,rx+128,y+100,'+5%',26,WHITE,width=60,anchor='end',owner=owner,role='axis')
            else:
                for j,hh in enumerate([24,42,63]):d.rect(rx+j*43,cy+26-hh,27,hh,'#80BA9D')
        elif sid==6:
            d.circle(rx+27,cy-14,12,'#E6CC98');d.circle(rx+103,cy-14,12,'#E6CC98')
            d.rect(rx+9,cy+3,36,29,'#7396A7');d.rect(rx+85,cy+3,36,29,'#7396A7')
            d.line([(rx+52,cy-18),(rx+79,cy-18)],WHITE,3)
        elif sid==7:
            d.rect(rx+19,cy-10,102,45,'#D8C296')
            d.raw(f'<path d="M {rx+40} {cy-10} q 30 -58 60 0" fill="none" stroke="{GOLD}" stroke-width="5"/>')
        elif sid==8:
            d.line([(rx+8,cy-23),(rx+114,cy+28)],'#DCA991',8)
            d.polygon([(rx+121,cy+34),(rx+84,cy+29),(rx+113,cy+4)],'#DCA991')
        elif sid==9:
            for j in range(7):d.circle(rx+j*18,cy,5,WHITE if j<6 else 'none',WHITE,1)
            d.line([(rx,cy+24),(rx+124,cy+24)],'#76B9BE',2)
        elif sid==10:
            for px in [rx+28,rx+98]:d.line([(px,cy-35),(px,cy+34)],WHITE,4)
            d.ellipse(rx+63,cy+5,24,12,GOLD)
        elif sid==11:
            d.polygon([(rx+9,cy),(rx+43,cy-14),(rx+102,cy-14),(rx+133,cy),(rx+97,cy+15),(rx+43,cy+15)],WHITE)
            for xx in [rx+32,rx+103]:d.rect(xx,cy-23,12,46,'#111A1E')
            d.rect(rx+62,cy-21,18,40,GOLD)

def leads(d,stories,variant):
    for s,(x,w) in zip(stories[:3],[(40,920),(976,508),(1500,508)]):
        y=418;h=512;owner=f'story-{s["id"]}';a=ARTICLES[s['source_id']]
        d.rect(x,y,w,h,PAPER,RULE,extra=f'data-card="{s["id"]}" data-padding="24" data-tier="lead"')
        scene(d,s,x,y,w,200 if s['id']==1 else 220,variant)
        size=72 if s['id']==1 else 48
        for j,value in enumerate(a['head']):
            text(d,x+30,692+j*(86 if s['id']==1 else 56),value,size,serif=True,bold=True,
                 width=w-48,owner=owner,role='headline')
        text(d,x+26,824,'WHY IT MATTERS',26,bold=True,width=w-50,owner=owner,role='why-label')
        for j,value in enumerate(a['why']):
            text(d,x+24,856+j*32,value,28 if s['id']==1 else 26,width=w-48,owner=owner,role='why')
        line(d,898,x+24,w-48)
        if s['id']==1:status(d,x+24,924,w-48,s['tag'],a['source'],owner)
        else:
            # Full-size source and evidence occupy distinct lines, never scaled to fit.
            text(d,x+24,791,a['source'],26,MUTED,width=w-48,owner=owner,role='source')
            shape(d,x+24,903,s['tag']);text(d,x+58,924,NAMES[s['tag']],26,bold=True,width=w-82,owner=owner,role='status')

def cards(d,stories,variant):
    width=480
    for i,s in enumerate(stories[3:11]):
        row,col=divmod(i,4);x=40+col*496;y=946+row*320;h=312
        owner=f'story-{s["id"]}';a=ARTICLES[s['source_id']]
        d.rect(x,y,width,h,PAPER,RULE,extra=f'data-card="{s["id"]}" data-padding="24" data-tier="support"')
        scene(d,s,x,y,width,106,variant)
        for j,value in enumerate(a['head']):
            text(d,x+30,y+151+j*50,value,40,serif=True,bold=True,width=width-54,owner=owner,role='headline')
        text(d,x+26,y+236,'WHY IT MATTERS',26,bold=True,width=width-50,owner=owner,role='why-label')
        text(d,x+26,y+268,a['why'][0],26,width=width-50,owner=owner,role='why')
        # The source and the word/shape key have one fixed slot across every card.
        status(d,x+24,y+302,width-48,s['tag'],a['source'],owner)

def world_map(d,stories):
    x,y,w,h=40,1590,596,346
    d.rect(x,y,w,h,NAVY,extra='data-map="world"')
    text(d,x+20,y+33,'PINS 1–11 = DRAWN STORIES',26,GOLD,bold=True,width=w-40)
    left,top,mw,mh=x+24,y+49,w-48,224
    project=lambda lon,lat:(left+(lon+180)/360*mw,top+(80-lat)/140*mh)
    coasts=[[(-168,68),(-115,70),(-60,52),(-78,14),(-104,24),(-126,51)],
       [(-81,10),(-49,1),(-35,-7),(-53,-33),(-69,-54),(-78,-18)],
       [(-15,35),(10,37),(34,28),(48,9),(33,-30),(18,-35),(-8,6)],
       [(-9,36),(-5,59),(28,70),(80,74),(176,61),(145,40),(120,22),(103,5),(76,9),(56,25),(36,33)],
       [(112,-23),(119,-14),(143,-12),(153,-28),(137,-40),(116,-34)],
       [(166,-35),(177,-40),(168,-47)],[(130,32),(141,43),(144,44),(137,33)]]
    for coast in coasts:d.polygon([project(*p) for p in coast],'#4B8B6B')
    placed=[];markers=[];radius=20
    for s in stories[:11]:
        ax,ay=project(s['lon'],s['lat']);chosen=None
        for dist in range(0,181,2):
            for k in range(1 if dist==0 else 90):
                angle=math.tau*k/90;px=ax+math.cos(angle)*dist;py=ay+math.sin(angle)*dist
                if not(left+radius<=px<=left+mw-radius and top+radius<=py<=top+mh-radius):continue
                if all(math.hypot(px-qx,py-qy)>=radius*2+5 for qx,qy in placed):chosen=(px,py);break
            if chosen:break
        if not chosen:raise ValueError('Map label cannot fit')
        px,py=chosen;placed.append(chosen);markers.append((s,ax,ay,px,py))
    for s,ax,ay,px,py in markers:
        d.line([(ax,ay),(px,py)],'#B4CDBD',1);d.circle(ax,ay,2,GOLD)
    for s,ax,ay,px,py in markers:
        d.raw(f'<g data-marker="{s["id"]}" data-lat="{s["lat"]}" data-lon="{s["lon"]}">')
        d.circle(px,py,radius,BANDS[band(s)],WHITE,1)
        text(d,px,py+10,str(s['id']),28,WHITE,bold=True,anchor='middle',width=38,owner=f'pin-{s["id"]}',role='pin')
        d.raw('</g>')
    text(d,x+20,y+306,'Pins nudged; lines meet source locations.',26,WHITE,width=w-40)
    text(d,x+20,y+338,'Map schematic; briefs 12–21 listed right.',26,WHITE,width=w-40)

def briefs(d,stories,variant):
    text(d,662,1621,'10 MORE REPORTS FROM FRIDAY',28,bold=True,width=1346)
    for i,(s,b) in enumerate(zip(stories[11:],BRIEFS)):
        col,row=divmod(i,5);x=662+col*682;yy=1652+row*64;owner=f'story-{s["id"]}'
        # Evidence word and source stay visible; no date repeated on every report.
        head=b['head']
        if variant in ('H2','H3'):
            if s['source_id']==18:head='UN: admit Albanese to Costa Rica'
            elif s['source_id']==19:head='Sources: Air Force cloud breach'
            label=f'{s["id"]:02d} {NAMES[s["tag"]]} · {head}'
        else:label=f'{s["id"]:02d} {head}'
        text(d,x,yy,label,26,bold=True,width=656,owner=owner,role='brief')
        text(d,x,yy+31,'WHY IT MATTERS: '+b['why']+' · '+b['source'],26,width=656,owner=owner,role='why')
        d.raw('<title>'+escape(NAMES[s['tag']]+' | '+b['field'])+'</title>')

def footer(d):
    line(d,1948,color=INK)
    for i,tag in enumerate(['OFFICIAL','OFFICIALS','REPORTED','FORECAST','CLAIM']):
        x=52+i*390;shape(d,x,1956,tag)
        text(d,x+34,1978,NAMES[tag],26,bold=True,width=330,role='legend')
    text(d,40,2009,'DATE CHECK · 27 NOV ONLY · 26 NOV excluded: Kuwait, Brussels, storm onset, Khasab.',26,bold=True)
    text(d,40,2040,'No later election results. Older incidents appear only as Friday reports. Art is symbolic.',26)

def html(variant):
    issue,stories=selected();d=Cover();d.rect(0,0,2048,2048,PAPER)
    evidence=[{k:s[k] for k in ('id','source_id','source','tag','reported','lat','lon','url')} for s in stories]
    d.raw('<metadata id="edition-evidence" data-evidence="'+escape(json.dumps(evidence),quote=True)+'"/>')
    header(d,stories);leads(d,stories,variant);cards(d,stories,variant);world_map(d,stories);briefs(d,stories,variant);footer(d)
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048" role="img" aria-labelledby="edition-title" data-variant="'+variant+'">'
    svg+='<title id="edition-title">'+escape(issue['title'])+'</title>'+''.join(d.parts)+'</svg>'
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>'+escape(issue['title'])+'</title><style>html,body{margin:0;width:2048px;height:2048px;background:#F7F3EB}svg{display:block}</style></head><body>'+svg+'</body></html>'

AUDIT=r'''() => {
 const errors=[];
 const texts=[...document.querySelectorAll('.audit-text')].map(el=>{const b=el.getBoundingClientRect();return {
  id:el.id,text:el.textContent,owner:el.dataset.owner,role:el.dataset.role,size:+el.getAttribute('font-size'),
  box:{x:b.x,y:b.y,w:b.width,h:b.height},allowed:el.dataset.bounds.split(',').map(Number)};});
 for(const t of texts){const b=t.box,[x,y,w,h]=t.allowed;
  if(t.size<26)errors.push({kind:'font-floor',text:t.text});
  if(b.x<x-.4||b.y<y-.4||b.x+b.w>x+w+.4||b.y+b.h>y+h+.4)errors.push({kind:'text-clipping',text:t.text,box:b,allowed:t.allowed});
  if(b.x<12||b.y<12||b.x+b.w>2036||b.y+b.h>2048)errors.push({kind:'canvas-clipping',text:t.text});
 }
 for(let i=0;i<texts.length;i++)for(let j=i+1;j<texts.length;j++){
  const a=texts[i].box,b=texts[j].box;
  if(Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>.6&&Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>.6)
   errors.push({kind:'overlap',a:texts[i].text,b:texts[j].text});
 }
 const cards=[...document.querySelectorAll('[data-card]')];
 let minimumImageHeadlineGap=Infinity;
 for(const c of cards){const b=c.getBoundingClientRect(),owned=texts.filter(t=>t.owner===`story-${c.dataset.card}`);
  for(const t of owned){
   if(t.box.x<b.x+24-.5||t.box.x+t.box.w>b.x+b.width-24+.5)errors.push({kind:'padding',id:c.dataset.card,text:t.text});
   if(t.box.y<b.y-.5||t.box.y+t.box.h>b.y+b.height+.5)errors.push({kind:'vertical-card-clipping',id:c.dataset.card,text:t.text});
  }
  const art=document.querySelector(`[data-art="${c.dataset.card}"]`).getBoundingClientRect();
  const gap=Math.min(...owned.filter(t=>t.role==='headline').map(t=>t.box.y))-art.bottom;
  minimumImageHeadlineGap=Math.min(minimumImageHeadlineGap,gap);
  if(gap<7.9)errors.push({kind:'image-headline-gap',id:c.dataset.card,gap});
 }
 const evidence=JSON.parse(document.querySelector('#edition-evidence').dataset.evidence);
 const markers=[...document.querySelectorAll('[data-marker]')];
 if(evidence.length!==21||texts.filter(t=>t.role==='brief').length!==10||cards.length!==11)errors.push({kind:'story-count'});
 if(markers.length!==11||markers.some((m,i)=>+m.dataset.marker!==i+1))errors.push({kind:'marker-count'});
 for(const m of markers){
  const s=evidence.find(s=>s.id===+m.dataset.marker),c=m.querySelector('circle');
  if(!s||s.lat!==+m.dataset.lat||s.lon!==+m.dataset.lon)errors.push({kind:'map-coordinate-mismatch'});
  const x=+c.getAttribute('cx'),y=+c.getAttribute('cy'),r=+c.getAttribute('r');
  if(x-r<64||x+r>612||y-r<1639||y+r>1863)errors.push({kind:'marker-outside-frame'});
 }
 for(let i=0;i<markers.length;i++)for(let j=i+1;j<markers.length;j++){
  const a=markers[i].querySelector('circle'),b=markers[j].querySelector('circle');
  const gap=Math.hypot(+a.getAttribute('cx')-b.getAttribute('cx'),+a.getAttribute('cy')-b.getAttribute('cy'))-40;
  if(gap<4.95)errors.push({kind:'marker-overlap'});
 }
 const regions=texts.filter(t=>t.role==='region');
 if(regions.length!==10||regions.reduce((n,t)=>n+Number(t.text.match(/\d+$/)[0]),0)!==21)errors.push({kind:'region-count'});
 const lead=texts.filter(t=>t.role==='headline'&&t.owner==='story-1');
 const others=texts.filter(t=>t.role==='headline'&&['story-2','story-3'].includes(t.owner));
 const ratio=Math.max(...others.map(t=>t.size))/Math.min(...lead.map(t=>t.size));
 if(ratio>.7)errors.push({kind:'lead-hierarchy'});
 for(const s of evidence){
  const owned=texts.filter(t=>t.owner===`story-${s.id}`);
  if(!owned.some(t=>t.role==='why'))errors.push({kind:'missing-why',id:s.id});
  if(s.id<=11&&!owned.some(t=>t.role==='source'))errors.push({kind:'missing-source',id:s.id});
  if(s.reported!=='2026-11-27'||!s.url.startsWith('https://'))errors.push({kind:'dated-source-missing',id:s.id});
  if(s.id<=11&&!owned.some(t=>t.role==='status'&&t.text===({OFFICIAL:'OFFICIAL',OFFICIALS:'ON RECORD',REPORTED:'REPORTED',FORECAST:'FORECAST',CLAIM:'CLAIM'})[s.tag]))errors.push({kind:'evidence-word-missing',id:s.id});
  if(s.id>11&&document.querySelector('svg').dataset.variant!=='H1'&&!owned.some(t=>t.role==='brief'&&t.text.includes(({OFFICIALS:'ON RECORD'})[s.tag]||s.tag)))errors.push({kind:'brief-evidence-missing',id:s.id});
 }
 if(!texts.some(t=>t.role==='date'&&t.text==='FRIDAY, 27 NOVEMBER 2026'))errors.push({kind:'date-missing'});
 for(const clock of ['01:00','02:21','13:30','18:00'])if(!texts.some(t=>t.role==='utc'&&t.text.startsWith(clock)))errors.push({kind:'utc-clock-missing',clock});
 if(evidence.find(s=>s.source_id===3)?.tag!=='CLAIM')errors.push({kind:'claim-promoted'});
 if(document.querySelector('svg').dataset.variant!=='H1'&&!document.querySelector('[data-claim-rail]'))errors.push({kind:'claim-rail-missing'});
 return {pass:errors.length===0,errors,texts,textCount:texts.length,storyCount:evidence.length,cardCount:cards.length,
 markerCount:markers.length,minimumFinalFont:Math.min(...texts.map(t=>t.size))/2,leadRatio:ratio,minimumImageHeadlineGap};
}'''

def render(name,variant,output):
    work=ROOT/'.makefun-kit'/'layout-audits'/name;work.mkdir(parents=True,exist_ok=True)
    path=work/'edition.html';path.write_text(html(variant),encoding='utf-8');hashes=[];reports=[]
    with sync_playwright() as pw:
        for run in (1,2):
            browser=pw.chromium.launch(executable_path=browser_path(),headless=True,args=['--disable-gpu','--font-render-hinting=none'])
            page=browser.new_page(viewport={'width':2048,'height':2048},device_scale_factor=1,locale='en-GB',timezone_id='UTC')
            errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
            page.goto(path.as_uri());page.evaluate('document.fonts.ready');report=page.evaluate(AUDIT)
            report['consoleErrors']=errors;report['pass']=report['pass'] and not errors
            (work/f'geometry-{run}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
            page.screenshot(path=str(work/f'master-{run}.png'));browser.close()
            if not report['pass']:print(json.dumps(report['errors'],indent=2,ensure_ascii=True));raise ValueError('Geometry gate failed')
            im=Image.open(work/f'master-{run}.png').convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
            final=work/f'entry-{run}.png';im.save(final,optimize=True,compress_level=9)
            im.resize((300,300),Image.Resampling.LANCZOS).save(work/f'thumbnail-{run}.png')
            hashes.append(hashlib.sha256(final.read_bytes()).hexdigest());reports.append(report)
    if hashes[0]!=hashes[1]:raise ValueError('Non-deterministic renders')
    raw=(work/'entry-1.png').read_bytes()
    if len(raw)>=900000:raise ValueError('PNG over size budget')
    output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(raw)
    result={'pass':True,'variant':variant,'bytes':len(raw),'sha256':hashes[0],'repeatSha256':hashes[1],
      'minimumFinalFont':reports[0]['minimumFinalFont'],'textCount':reports[0]['textCount'],'stories':21,'scenes':11,
      'briefs':10,'regions':10,'markers':11,'leadRatio':reports[0]['leadRatio']}
    result['minimumImageHeadlineGap']=reports[0]['minimumImageHeadlineGap']
    with zipfile.ZipFile(work/'candidate-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for name in ['build_cover.py','make_artwork.py','cartography.py','stories.json','issue.json']:archive.write(ROOT/name,name)
    (work/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2));return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pass-name',default='C7-BEST')
    p.add_argument('--variant',choices=['H1','H2','H3'],default='H3');p.add_argument('--output',type=Path,default=ROOT/'entry.png')
    a=p.parse_args();render(a.pass_name,a.variant,a.output.resolve())

if __name__=='__main__':main()
