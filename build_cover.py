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
import struct
import zipfile
import zlib
from functools import lru_cache
from PIL import Image, ImageFont
from playwright.sync_api import sync_playwright
from make_artwork import Drawing, load_ledger, browser_path, measure, PAPER, INK, RULE, NAVY, WHITE, GOLD
from editorial_data import (BRIEFS, COUNTRIES, COUNTRY_BANDS, CONFIRMED, coverage,
                            evidence_tag, EVIDENCE_FACTS, EVIDENCE_ORDER, PUBLISHERS, PRIMARY_PUBLISHERS,
                            EVIDENCE_DEFINITIONS, UTC_CLOCK_EVENTS)

ROOT=Path(__file__).resolve().parent
FLOOR=26
MUTED="#39444B"
BANDS={"N AMER":"#285573","LAT AMER":"#425E30","N AFRICA":"#805427",
       "SUBSAHARA":"#644927","EUROPE":"#34686A","MID EAST":"#A43732",
       "S ASIA":"#665187","E ASIA":"#82441E","SE ASIA":"#386051","OCEANIA":"#226049","GLOBAL":"#515864"}
BAND_LABELS={"N AMER":"N AMERICA","LAT AMER":"LAT AMERICA"}
NAMES={"CONFIRMED":"CONFIRMED","OFFICIAL":"OFFICIAL","OFFICIALS":"ON RECORD","REPORTED":"REPORTED","FORECAST":"FORECAST","CLAIM":"CLAIM"}
SHIFT=-44
ACTIVE_VARIANT='H7'
REPAIR_LAYOUT='compact'
SYMBOLS={'CONFIRMED':'square','OFFICIAL':'diamond','OFFICIALS':'cross','REPORTED':'circle','FORECAST':'strip','CLAIM':'double-ring'}
DEFINITIONS={'CONFIRMED':'2+ independent','OFFICIAL':'primary record','OFFICIALS':'named source','REPORTED':'news report','FORECAST':'expected','CLAIM':'unverified'}
# Concise factual copy, never a fabricated time series or a quote invented for art.
ARTICLES={
 5:{"head":["Sudan: rights group","reports 14 killed"],"why":["12 in East Darfur; two in West Kordofan.","Observatory attributes attacks to RSF."],"source":"Anadolu / Observatory","callout":"14","label":"12 DARFUR + 2 KORDOFAN","field":"Conflict"},
 1:{"head":["NZ coalition","one seat short"],"why":["65 of 130 seats; 66 needed.","Final count denies a majority."],"source":"NZ Electoral Commission","callout":"65 / 130","label":"66 NEEDED","field":"Elections"},
 2:{"head":["US stocks rally","in half-day trade"],"why":["S&P +1.60%; Nasdaq +2.31%.","Gains end a shortened week."],"source":"Reuters / AP","callout":"+1.60%","label":"S&P 500 AT CLOSE","field":"Markets"},
 3:{"head":["Iran says tanker","hit Hormuz mine"],"why":["Ship and incident unconfirmed."],"source":"Reuters / JPost","callout":"CLAIM","label":"IRGC ACCOUNT","field":"Shipping"},
 4:{"head":["China’s CSI 300","jumps 4.2%"],"why":["Beijing’s pledge lifts stocks."],"source":"Reuters","callout":"+4.2%","label":"CSI 300 CLOSE","field":"Markets"},
 6:{"head":["Zelenskyy rejects","Trump’s Putin label"],"why":["Calls Putin an aggressor."],"source":"AP / BBC","callout":"TRUMP / PUTIN","label":"FRIEND REMARK","field":"Diplomacy"},
 7:{"head":["Tokyo core CPI","rises to 2.9%"],"why":["Year-on-year; 16-month high."],"source":"Reuters / stats","callout":"2.9%","label":"CPI · YEAR ON YEAR","field":"Inflation"},
 8:{"head":["Sensex loses","990 points"],"why":["Nifty falls 277; shares retreat."],"source":"NDTV","callout":"−990","label":"SENSEX POINTS","field":"Markets"},
 9:{"head":["Six fishers","return North"],"why":["One of seven chooses to stay."],"source":"Yonhap","callout":"6 + 1","label":"RETURN / STAY","field":"Migration"},
 10:{"head":["North Melbourne","win third AFLW flag"],"why":["44–18 seals third straight title."],"source":"AFL","callout":"44–18","label":"AFLW GRAND FINAL","field":"Sport"},
 11:{"head":["Antonelli tops FP1","at Lusail, Qatar"],"why":["Russell +0.507s; FP1, not race."],"source":"Formula 1","callout":"0.507s","label":"FP1 GAP","field":"Motorsport"},
}

def band(s):
    return coverage(s['source_id'])['band']

LARGE_BRIEFS={
  12:('Serb students nominate','Radomir Saičić for president.'),
  13:('AI shopping warning','Verify bots.'),
  14:('Taiwan GDP +13.28%','AI-led.'),
  15:('Germany OKs €556bn','2027.'),
  16:('OPEC+ hold','Q1.'),
  18:('UN urges Costa Rica','to let Francesca Albanese in.'),
  19:('Sources: USAF hack','Cloud.'),
  26:('Philippine VP won’t quit','Ruling.'),
  32:('Niger: 13 troops die','Thu.'),
  36:('Cairo crash: arrest','Earlier.'),
  17:('Hunger risk','16 hotspots.'),
  20:('Spain campaign ends','Sun.'),
  21:('Taiwan rallies end','Sat.'),
  22:('Poland: $300m AI deal','Arms.'),
  27:('Nigeria: 17 killed','Wed.'),
  28:('Shelters shut','Cuts.'),
  29:('Dutch seize 26 turtles','Earlier.'),
  35:('Zimbabwe cargo plan','$1.3bn hub.'),
  31:('Thai mine probe','Toxins.'),
  33:('SA: NHI pleas rejected','Process.')
}
FEATURED_BRIEFS={12,18}
READABLE_VARIANTS=('H5','H6')
READABLE_BRIEFS={
  12:('Serb students pick','Radomir Saičić for president.'),
  13:('AI shopping warning','Bots.'),
  14:('Taiwan GDP +13.28%','AI-led.'),
  15:('Germany OKs €556bn','2027.'),
  16:('OPEC+ hold','Q1.'),
  18:('UN urges Costa Rica','to let Francesca Albanese in.'),
  19:('Sources: USAF hack','Cloud.'),
  26:('Manila: VP won’t quit','Ruling.'),
  36:('Cairo crash: arrest','Earlier.'),
  17:('Hunger risk','16 hotspots.'),
  22:('Poland: $300m AI deal','Arms.'),
  28:('Shelter cuts','Shut.'),
  29:('Dutch seize 26 turtles','Earlier.'),
  35:('Zimbabwe cargo plan','$1.3bn.'),
  31:('Thai mine probe','Toxins.'),
  33:('SA court rejects pleas','NHI process; others remain.')
}

def edition_briefs(stories,variant):
    originals={b['source_id']:b for b in BRIEFS};output=[]
    for story in stories[11:]:
        brief=dict(originals[story['source_id']])
        if variant!='H1':brief['head'],brief['why']=LARGE_BRIEFS[story['source_id']]
        if variant in READABLE_VARIANTS:brief['head'],brief['why']=READABLE_BRIEFS[story['source_id']]
        if variant=='H7':
            sid=story['source_id']
            brief['head'],brief['why']=REPAIR_BRIEFS[sid]
            brief['source']=story['printed_source']
        output.append(brief)
    return output

def validate_issue(issue,stories):
    ids={tag:[s['id'] for s in stories if s['tag']==tag] for tag in NAMES}
    counts={tag:len(values) for tag,values in ids.items()}
    if issue.get('printed_status_ids')!=ids:raise ValueError('Status story IDs drifted from the issue ledger')
    if issue.get('printed_status_counts')!=counts:raise ValueError('Status counts drifted from the issue ledger')
    if issue.get('printed_status_shapes')!=SYMBOLS:raise ValueError('Status shapes drifted from the issue ledger')
    if issue.get('internal_field_count')!=len({s['field'] for s in stories}):raise ValueError('Internal field count mismatch')

def selected(variant=None):
    variant=variant or ACTIVE_VARIANT
    ledger=load_ledger(ROOT/'stories.json');issue=json.loads((ROOT/'issue.json').read_text(encoding='utf-8'))
    originals={s['id']:s for s in ledger['stories']}
    briefs=BRIEFS
    full_ids=[5,1,2,3,4,6,7,8,9,10,11]+[s['source_id'] for s in BRIEFS]
    if issue['full_edition']['source_ids']!=full_ids:raise ValueError('Selection ledger mismatch')
    if variant=='H7':pass
    elif variant in READABLE_VARIANTS:issue={**issue,**issue['readable_edition']}
    elif variant=='H2' and 'compact_edition' in issue:issue={**issue,**issue['compact_edition']}
    elif variant!='H2':issue={**issue,**issue['full_edition']}
    ids=issue['source_ids']
    if len(set(ids))!=len(ids):raise ValueError('Selection ledger mismatch')
    stories=[]
    for i,sid in enumerate(ids):
        s=dict(originals[sid],source_id=sid,id=i+1,country=COUNTRIES[sid],original_tag=originals[sid]['tag'])
        s['tag']=evidence_tag(s,ordered=variant=='H7')
        s['corroboration']=CONFIRMED.get(sid,[])
        s['printed_source']=ARTICLES[sid]['source'] if sid in ARTICLES else next(b['source'] for b in BRIEFS if b['source_id']==sid)
        if variant=='H7':
            s['printed_source']={1:'Elections NZ',15:'DW',28:'Reuters',29:'Reuters'}.get(sid,s['printed_source'])
            s['publisher_count']=len(PUBLISHERS[sid])
            s['publishers']=PUBLISHERS[sid]
            s['publisher_kind']='source' if sid in PRIMARY_PUBLISHERS else 'outlet'
            s['evidence_facts']=EVIDENCE_FACTS[sid]
        s['coverage_band']=band(s)
        s['field']=ARTICLES[sid]['field'] if sid in ARTICLES else next(b['field'] for b in BRIEFS if b['source_id']==sid)
        if issue['coverage_by_source'][str(sid)]!={k:coverage(sid)[k] for k in ('country','band')}:raise ValueError(f'Coverage audit drift: {sid}')
        stories.append(s)
    if len(set(band(s) for s in stories))!=11:raise ValueError('Eleven geographic coverage bands required')
    if issue['lead_source_id']!=5:raise ValueError('Editorial lead mismatch')
    validate_issue(issue,stories)
    if variant=='H7':
        if issue.get('clock_source_checks')!=UTC_CLOCK_EVENTS:raise ValueError('Clock source ledger drift')
        if issue.get('status_definitions')!=EVIDENCE_DEFINITIONS:raise ValueError('Evidence definition drift')
    return issue,stories

class Cover(Drawing):
    def text(self,x,y,value,size=26,color=INK,narrow=False,**kwargs):
        if size<FLOOR:raise ValueError(f'Below 13px final: {value}')
        super().text(x,y,value,size,color,**kwargs)
        if narrow:
            # A real condensed face, never textLength, CSS scaling or smaller type.
            self.parts[-1]=self.parts[-1].replace('font-family="Arial"','font-family="Arial Narrow"')

def text(d,x,y,value,size=26,color=INK,width=1968,owner='page',role='label',bold=False,serif=False,anchor='start',narrow=False):
    left=x-width if anchor=='end' else x-width/2 if anchor=='middle' else x
    d.text(x,y,value,size,color,bold=bold,serif=serif,anchor=anchor,narrow=narrow,
           bounds=[left-6,y-size*1.12,width+12,size*1.5],owner=owner,role=role)

def line(d,y,x=40,width=1968,color=RULE):d.line([(x,y),(x+width,y)],color,1)

def shape(d,x,y,tag,color=INK,scale=1):
    if tag not in SYMBOLS:raise ValueError(f'Unknown evidence shape: {tag}')
    d.raw(f'<g data-status-shape="{tag}" data-symbol="{SYMBOLS[tag]}" transform="translate({x} {y}) scale({scale})">')
    if tag=='CONFIRMED':d.rect(0,0,24,24,color)
    elif tag=='OFFICIAL':d.polygon([(12,0),(24,12),(12,24),(0,12)],color)
    elif tag=='OFFICIALS':d.raw(f'<path d="M 3 3 L 21 21 M 21 3 L 3 21" stroke="{color}" stroke-width="4" fill="none" stroke-linecap="square"/>')
    elif tag=='REPORTED':d.circle(12,12,10,color)
    elif tag=='FORECAST':d.rect(0,9,24,6,color)
    elif tag=='CLAIM':
        d.circle(12,12,10.5,'none',color,3)
        d.circle(12,12,5.5,'none',color,3)
    d.raw('</g>')

def status(d,x,y,w,tag,source,owner,dark=False,count=None):
    ink=WHITE if dark else INK
    shape(d,x,y-21,tag,ink)
    label_width=measure(NAMES[tag],26,bold=True)
    text(d,x+34,y,NAMES[tag],26,ink,width=label_width,owner=owner,role='status',bold=True)
    value=f'{count} · {source}' if count is not None else source
    text(d,x+w-2,y,value,26,ink,width=w-label_width-44,owner=owner,role='source',anchor='end')

def header(d,stories,variant):
    line(d,8,color=INK)
    text(d,40,65,'THE DAY, DRAWN',56,bold=True,width=1000,role='brand')
    text(d,2008,40,'FRIDAY EDITION · FOLIO 01 · FREE',28,width=1050,anchor='end',role='folio')
    text(d,2008,70,f'{len(stories)} STORIES · 10 REGIONS · 11 SCENES',26,width=1180,anchor='end',role='edition-count')
    text(d,38,155,'FRIDAY, 27 NOVEMBER 2026',84,serif=True,bold=True,width=1972,role='date')
    counts=Counter(band(s) for s in stories)
    text(d,2008,114,f'GLOBAL: {counts["GLOBAL"]} CROSS-BORDER REPORTS',28,anchor='end',width=620,role='global-coverage',bold=True)
    text(d,2008,155,'Match map pins to stories.',26,anchor='end',width=620,role='guide')
    x=40
    for name,color in BANDS.items():
        if name=='GLOBAL':continue
        label=f'{BAND_LABELS.get(name,name)} {counts[name]}';w=math.ceil(measure(label,26,bold=True))+18
        d.rect(x,186,w,34,color)
        text(d,x+9,214,label,26,WHITE,bold=True,width=w-18,role='region')
        x+=w+5
    # The six numbers already live in their correct stories. Do not put an
    # unrelated market/region grid directly below geographical coverage chips.
    d.rect(40,234,1968,34,'#1C252E',extra='data-timeline="independent"')
    text(d,54,260,'UTC CLOCK' if variant=='H7' else 'UTC TIMELINE',26,GOLD,width=218,bold=True,role='utc-title')
    by_source={s['source_id']:s for s in stories}
    if variant=='H7':
        for index,event in enumerate(UTC_CLOCK_EVENTS):
            xx=292+index*429;story_id=by_source[event['source_id']]['id']
            d.line([(xx-12,238),(xx-12,264)],'#71818B',1)
            d.raw(f'<g data-timeline-story="{story_id}" data-source-id="{event["source_id"]}" data-clock="{event["clock"] or ""}" data-event-kind="{event["kind"]}" data-precision="{event["precision"]}">')
            value=(event['clock']+' '+event['label']) if event['clock'] else ('DATE ONLY · '+event['label'])
            text(d,xx,260,f'{value} [{story_id:02d}]',26,WHITE,width=408,bold=True,role='utc')
            d.raw('</g>')
        return
    events=[('01:00',1,'NZ count','release'),('02:21',9,'Seoul report','publication'),
            ('13:30',3,'Hormuz report','publication'),('18:00',2,'NYSE close','market-close')]
    for index,(clock,sid,label,kind) in enumerate(events):
        xx=292+index*429;story_id=by_source[sid]['id']
        d.line([(xx-12,238),(xx-12,264)],'#71818B',1)
        d.raw(f'<g data-timeline-story="{story_id}" data-source-id="{sid}" data-clock="{clock}" data-event-kind="{kind}">')
        text(d,xx,260,f'{clock} {label} [{story_id:02d}]',26,WHITE,width=408,bold=True,role='utc')
        d.raw('</g>')

def seat_chart(d,x,y,w):
    # Each even row splits exactly in half. Coalition seats occupy the left
    # half of the chamber, not the misleading inner rings of the old chart.
    cx=x+w-154;cy=y+164
    d.raw(f'<g data-seat-chart="true" data-center-x="{cx}" data-left="{cx-116}" data-right="{cx+116}" data-top="{cy-116}" data-bottom="{cy+6}">')
    count=0
    for row,total in enumerate([18,22,26,30,34]):
        radius=42+row*17
        for n in range(total):
            angle=math.pi+math.pi*n/(total-1)
            count+=1
            coalition=n<total//2
            xx=cx+math.cos(angle)*radius;yy=cy+math.sin(angle)*radius
            d.raw(f'<circle cx="{xx:.3f}" cy="{yy:.3f}" r="3.6" fill="{GOLD if coalition else "#648477"}" data-seat="{count}" data-coalition="{str(coalition).lower()}"/>')
    d.raw('</g>')

def scene(d,s,x,y,w,h,variant):
    sid=s['source_id'];a=ARTICLES[sid];owner=f'story-{s["id"]}'
    bg='#0B3B2E' if sid in (1,9,10) else NAVY
    d.rect(x,y,w,h,bg,extra=f'data-art="{s["id"]}"')
    place_label='Lusail, Qatar' if sid==11 else s['place'].upper()
    label=f'{s["id"]:02d}  '+('SUDAN · SUBSAHARA' if sid==5 else place_label)
    if sid==3:
        label=f'{s["id"]:02d}  2 OUTLETS · CLAIM' if variant=='H7' else f'{s["id"]:02d}  UNCONFIRMED / HORMUZ'
        d.rect(x,y,w,40,INK,extra='data-claim-rail="true"')
    text(d,x+24,y+30,label,26,WHITE,bold=True,width=w-48,owner=owner,role='scene-label')
    compact=variant=='H7' and REPAIR_LAYOUT!='anchor' and s['id']>3
    if compact:d.raw('<g transform="translate(0 -20)">')
    if sid==5:
        text(d,x+28,y+145,'14',104,GOLD,bold=True,width=225,owner=owner,role='callout')
        text(d,x+28,y+194,'14 KILLED, GROUP SAYS',26,WHITE,bold=True,width=390,owner=owner)
        for n in range(14):
            if n<12:xx,yy=x+424+(n%4)*42,y+50+(n//4)*38;group='Darfur'
            else:xx,yy=x+736+(n-12)*42,y+88;group='Kordofan'
            d.rect(xx,yy,28,28,GOLD if n<12 else WHITE,
                   extra=f'data-death-unit="{n+1}" data-group="{group}"')
        text(d,x+394,y+194,'12 E. Darfur',26,WHITE,width=240,bold=True,owner=owner)
        text(d,x+666,y+194,'2 W. Kordofan',26,WHITE,width=230,bold=True,owner=owner)
    elif sid==1:
        seat_chart(d,x+8,y+5,w-16)
        text(d,x+24,y+128,'65 / 130',46,GOLD,bold=True,width=205,owner=owner,role='callout')
        text(d,x+24,y+181,'66 NEEDED',26,WHITE,bold=True,width=190,owner=owner)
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
        size=36 if sid==6 else 40 if compact else 48 if sid==3 else 54
        text(d,x+24,y+(94 if compact else 91),a['callout'],size,GOLD,bold=True,width=w-205,owner=owner,role='callout')
        rx=x+w-158;cy=y+71
        if sid==3:
            d.rect(rx+23,cy-17,28,23,WHITE);d.polygon([(rx,cy),(rx+133,cy),(rx+113,cy+25),(rx+18,cy+25)],WHITE)
            d.line([(rx-5,cy+33),(rx+138,cy+33)],'#76B9BE',2)
        elif sid==4:
            if variant in ('H1','H2','H3','H7'):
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
            d.line([(rx,y+47),(rx,y+98)],WHITE,1)
            for yy,value in [(y+51,44),(y+82,18)]:
                d.rect(rx,yy,84*value/44,12,GOLD if value==44 else '#84C9AB',
                       extra=f'data-score-value="{value}" data-score-origin="0"')
                text(d,x+w-28,yy+17,str(value),26,WHITE,bold=True,anchor='end',width=40,owner=owner,role='score-label')
        elif sid==11:
            d.polygon([(rx+9,cy),(rx+43,cy-14),(rx+102,cy-14),(rx+133,cy),(rx+97,cy+15),(rx+43,cy+15)],WHITE)
            for xx in [rx+32,rx+103]:d.rect(xx,cy-23,12,46,'#111A1E')
            d.rect(rx+62,cy-21,18,40,GOLD)
    if compact:d.raw('</g>')

def inline_why(d,x,y,width,value,owner,body_size=26,narrow=True):
    prefix='WHY IT MATTERS';prefix_width=brief_font(26,True).getlength(prefix)/4
    body_width=(brief_font(body_size).getlength(value)/4 if narrow else measure(value,body_size))
    if prefix_width+8+body_width>width:raise ValueError(f'Inline WHY cannot fit without shrinking: {value}')
    text(d,x,y,prefix,26,bold=True,width=prefix_width,owner=owner,role='why-label',narrow=True)
    text(d,x+prefix_width+8,y,value,body_size,width=width-prefix_width-8,owner=owner,role='why',narrow=narrow)

def leads(d,stories,variant):
    if variant=='H7':return repaired_leads(d,stories)
    roomy=True;shift=SHIFT-26-(0 if variant=='H1' else 70)
    for s,(x,w) in zip(stories[:3],[(40,920),(976,508),(1500,508)]):
        y=418+shift;h=480 if roomy else 512;owner=f'story-{s["id"]}';a=ARTICLES[s['source_id']]
        d.rect(x,y,w,h,PAPER,RULE,extra=f'data-card="{s["id"]}" data-padding="24" data-tier="lead"')
        scene(d,s,x,y,w,200 if s['id']==1 else 220,variant)
        size=72 if s['id']==1 else 48
        for j,value in enumerate(a['head']):
            text(d,x+30,692+shift+j*(86 if s['id']==1 else 56),value,size,serif=True,bold=True,
                  width=w-48,owner=owner,role='headline')
        if roomy:
            first_why='S&P +1.60% at close.' if s['source_id']==2 else a['why'][0]
            inline_why(d,x+26,824+shift,w-50,first_why,owner,28 if s['id']==1 else 26,s['id']!=1)
            text(d,x+24,856+shift,a['why'][1],28 if s['id']==1 else 26,width=w-48,owner=owner,role='why')
            line(d,866+shift,x+24,w-48)
            status(d,x+24,892+shift,w-48,s['tag'],a['source'],owner)
        else:
            text(d,x+26,824+shift,'WHY IT MATTERS',26,bold=True,width=w-50,owner=owner,role='why-label')
            for j,value in enumerate(a['why']):
                text(d,x+24,856+shift+j*32,value,28 if s['id']==1 else 26,width=w-48,owner=owner,role='why')
            line(d,898+shift,x+24,w-48)
            if s['id']==1:status(d,x+24,924+shift,w-48,s['tag'],a['source'],owner)
            else:
                text(d,x+24,791+shift,a['source'],26,MUTED,width=w-48,owner=owner,role='source')
                shape(d,x+24,903+shift,s['tag']);text(d,x+58,924+shift,NAMES[s['tag']],26,bold=True,width=w-82,owner=owner,role='status')

def cards(d,stories,variant):
    if variant=='H7':return repaired_cards(d,stories)
    width=480;roomy=True;shift=SHIFT-26-(0 if variant=='H1' else 70)
    compact={3:'Ship, mine unconfirmed.',4:'Pledge lifts stocks.',6:'Calls Putin aggressor.',
             7:'YoY; 16-month high.',8:'Nifty −277; shares fall.',9:'One stays in the South.',
             10:'Third straight, 44–18.',11:'Russell +0.507s, FP1.'}
    for i,s in enumerate(stories[3:11]):
        row,col=divmod(i,4);x=40+col*496
        y=(914 if roomy else 946)+shift+row*(288 if roomy else 320);h=280 if roomy else 312
        owner=f'story-{s["id"]}';a=ARTICLES[s['source_id']]
        d.rect(x,y,width,h,PAPER,RULE,extra=f'data-card="{s["id"]}" data-padding="24" data-tier="support"')
        scene(d,s,x,y,width,106,variant)
        for j,value in enumerate(a['head']):
            text(d,x+30,y+151+j*50,value,40,serif=True,bold=True,width=width-54,owner=owner,role='headline')
        if roomy:inline_why(d,x+26,y+236,width-52,compact[s['source_id']],owner)
        else:
            text(d,x+26,y+236,'WHY IT MATTERS',26,bold=True,width=width-50,owner=owner,role='why-label')
            text(d,x+26,y+268,a['why'][0],26,width=width-50,owner=owner,role='why')
        # The source and the word/shape key have one fixed slot across every card.
        status(d,x+24,y+(270 if roomy else 302),width-48,s['tag'],a['source'],owner)

def repaired_leads(d,stories):
    compact=REPAIR_LAYOUT!='anchor'
    if not compact:
        # The H1 preflight keeps the original card heights as a falsifiable anchor.
        return leads(d,stories,'H3')
    for s,(x,w) in zip(stories[:3],[(40,920),(976,508),(1500,508)]):
        y=278;owner=f'story-{s["id"]}';a=ARTICLES[s['source_id']]
        d.rect(x,y,w,414,PAPER,RULE,extra=f'data-card="{s["id"]}" data-padding="24" data-tier="lead"')
        scene(d,s,x,y,w,200 if s['id']==1 else 220,'H7')
        size=72 if s['id']==1 else 48
        for j,value in enumerate(a['head']):
            text(d,x+30,(552 if s['id']==1 else 550)+j*(82 if s['id']==1 else 56),value,size,serif=True,bold=True,width=w-48,owner=owner,role='headline')
        if s['id']==1:
            text(d,x+174,684,'Rights group blames RSF.',28,width=414,owner=owner,role='why')
        else:
            inline_why(d,x+26,647,w-50,'No majority.' if s['id']==2 else 'Holiday gains.',owner)
        status(d,x+24,684 if s['id']==1 else 685,w-48,s['tag'],s['printed_source'],owner,count=s['publisher_count'])

def repaired_cards(d,stories):
    if REPAIR_LAYOUT=='anchor':return cards(d,stories,'H3')
    clauses={3:'Ship, mine unconfirmed.',4:'Pledge lifts stocks.',6:'Calls Putin aggressor.',
             7:'YoY; 16-month high.',8:'Nifty −277; shares fall.',9:'One stays in the South.',
             10:'Third straight, 44–18.',11:'Russell +0.507s, FP1.'}
    for index,s in enumerate(stories[3:11]):
        row,col=divmod(index,4);x=40+col*496;y=708+row*260;w=480;owner=f'story-{s["id"]}'
        d.rect(x,y,w,252,PAPER,RULE,extra=f'data-card="{s["id"]}" data-padding="24" data-tier="support"')
        scene(d,s,x,y,w,84,'H7')
        for j,value in enumerate(ARTICLES[s['source_id']]['head']):
            text(d,x+30,y+129+j*48,value,40,serif=True,bold=True,width=w-54,owner=owner,role='headline')
        inline_why(d,x+26,y+212,w-52,clauses[s['source_id']],owner)
        status(d,x+24,y+246,w-48,s['tag'],s['printed_source'],owner,count=s['publisher_count'])

REPAIR_BRIEFS={
  12:('Serb students pick','Radomir Saičić for president.'),
  13:('AI shopping warning','AI advice.'),14:('Taiwan GDP +13.28%','AI-led forecast.'),
  15:('Germany OKs €556bn','2027 budget.'),16:('GLOBAL: OPEC+ hold','Q1.'),
  18:('UN urges Costa Rica','to let Francesca Albanese in.'),
  19:('Sources: USAF hack','Earlier.'),26:('Manila: VP won’t quit','Case.'),
  32:('Niger: 13 troops die','Toll.'),36:('Cairo crash: arrest','Earlier.'),
  17:('GLOBAL: Hunger risk','16 hotspots.'),20:('Spain campaign ends','Final.'),
  21:('Taiwan rallies end','Final rallies.'),22:('Poland: $300m AI deal','Arms.'),
  27:('Nigeria: 17 killed','Toll.'),28:('GLOBAL: Shelters shut','Cuts.'),
  29:('Dutch seize 26 turtles','Reported 27 Nov; seizure earlier.'),
  35:('Zimbabwe cargo plan','$1.3bn.'),31:('Thai mine probe','Toxic.'),
  33:('South Africa: court rejects NHI process challenges','Other constitutional suits remain.')
}

def wrap_fixed(value,size,width,bold=False):
    """Wrap complete words without clipping, condensation or changing font size."""
    lines=[];line=''
    for word in value.split():
        if measure(word,size,bold=bold)>width:raise ValueError('Unbreakable word exceeds fixed type width: '+word)
        trial=(line+' '+word).strip()
        if line and measure(trial,size,bold=bold)>width:lines.append(line);line=word
        else:line=trial
    if line:lines.append(line)
    return lines

def repair_lines(s,b,width=504):
    sid=s['source_id'];tag=NAMES[s['tag']];count=s['publisher_count'];lines=[]
    # The long court account keeps its full headline and moves its ID into the
    # metadata line; it does not abbreviate South Africa or shrink the lettering.
    head=b['head'] if sid==33 else f'{s["id"]:02d} {b["head"]}'
    for j,value in enumerate(wrap_fixed(head,40,width,True)):
        lines.append((value,40,True,0,'brief' if j==0 else 'brief-continuation'))
    context=b['why'] if b['why'] in {'Thu.','Wed.','Sun.','Sat.'} else b['why'].rstrip('.')
    prefix=evidence_prefix(count,tag)
    if sid==33:prefix=f'{s["id"]:02d} / '+prefix
    if sid in {12,18,29,33}:
        for value in wrap_fixed(context,34,width):lines.append((value,34,False,0,'why'))
        if sid==18:
            lines.append(('COSTA RICA · LAT AMERICA',34,True,0,'brief-detail'))
        if sid==18:lines.append(('UN Palestine rapporteur',34,False,0,'brief-detail'))
        meta=prefix+'; '+b['source']
        for j,value in enumerate(wrap_fixed(meta,34,width-34)):
            lines.append((value,34,False,34,'brief-status' if j==0 else 'brief-source'))
    elif sid==15:
        lines.append((evidence_prefix(s['publisher_count'],s['tag']),34,False,34,'brief-status'))
        lines.append((context+'; '+b['source'],34,False,0,'why'))
    else:
        value=prefix+(';' + context if context else '')+'; '+b['source']
        for j,part in enumerate(wrap_fixed(value,34,width-34)):
            lines.append((part,34,False,34,'why' if j==0 else 'brief-source'))
    return lines

def evidence_prefix(count,tag):
    """One readable publisher-count/status format for every H7 brief."""
    return f'{count}-{NAMES.get(tag,tag)}'

def block_height(lines):
    return sum(46 if size==40 else 40 for value,size,bold,indent,role in lines)+5

def repair_columns(stories):
    entries=[(s,b,repair_lines(s,b)) for s,b in zip(stories[11:],edition_briefs(stories,'H7'))]
    # Exhaustive contiguous partitions preserve numbered reading order and keep
    # all of an account together. This is small (20 entries), deterministic.
    best=None
    for i in range(1,len(entries)-1):
        for j in range(i+1,len(entries)):
            columns=[entries[:i],entries[i:j],entries[j:]]
            heights=[sum(block_height(e[2]) for e in col) for col in columns]
            key=(max(heights),max(heights)-min(heights),i,j)
            if best is None or key<best[0]:best=(key,columns,heights)
    return best[1],best[2]

def repaired_briefs(d,stories):
    top=1422 if REPAIR_LAYOUT=='anchor' else 1264
    columns,heights=repair_columns(stories)
    if REPAIR_LAYOUT=='anchor':text(d,480,top-50,'20 MORE REPORTS · COUNT / STATUS / CONTEXT / SOURCE',28,bold=True,width=1528,role='brief-guide')
    d.raw('<metadata id="brief-layout" data-heights="'+escape(json.dumps(heights),quote=True)+'"/>')
    for col,entries in enumerate(columns):
        x=480+512*col;yy=top
        for s,b,lines in entries:
            d.raw(f'<g data-brief-entry="{s["id"]}" data-source-id="{s["source_id"]}">')
            for value,size,bold,indent,role in lines:
                if role in ('brief-status','why') and indent and not any(v[4]=='brief-status' for v in lines[:lines.index((value,size,bold,indent,role))]):
                    shape(d,x,yy-24,s['tag'])
                text(d,x+indent,yy,value,size,bold=bold,width=504-indent,owner=f'story-{s["id"]}',role=role)
                yy+=46 if size==40 else 40
            d.raw('</g>');yy+=5

def repaired_key(d,stories):
    top=1370 if REPAIR_LAYOUT=='anchor' else 1270
    text(d,64,top,'EVIDENCE / STORIES',28,bold=True,width=392,role='legend-title')
    definitions={'FORECAST':'future','CLAIM':'unverified','OFFICIAL':'primary',
                 'CONFIRMED':'2+ independent','OFFICIALS':'statement','REPORTED':'secondary'}
    counts=Counter(s['tag'] for s in stories)
    for i,tag in enumerate(EVIDENCE_ORDER):
        yy=top+38+36*i
        d.raw(f'<g data-legend-row="{tag}" data-count="{counts[tag]}">')
        shape(d,64,yy-22,tag)
        text(d,98,yy,NAMES[tag],28,bold=True,width=182,role='legend')
        text(d,316,yy,str(counts[tag]),28,bold=True,width=48,anchor='end',role='legend-count')
        text(d,456,yy,'indep.' if tag=='CONFIRMED' else definitions[tag],28,width=150,anchor='end',role='legend-definition')
        d.raw('</g>')
    for i,value in enumerate(['CONFIRMED: 2+ independent','outlets corroborate the fact.','CLAIM may have 2+ outlets','when still unverified.']):
        text(d,64,top+262+32*i,value,26,width=392,role='evidence-definition')

def evidence_key(d,stories,variant):
    if variant=='H7':return repaired_key(d,stories)
    normal=variant!='H1';roomy=True;title_y=1382 if normal else 1452;first_y=1420 if normal else 1490
    if variant=='H4':title_y-=12;first_y-=12
    text(d,64,title_y,'STATUS / STORIES',28,bold=True,width=432,role='legend-title')
    line(d,title_y+10,64,432)
    counts=Counter(s['tag'] for s in stories)
    for i,tag in enumerate(NAMES):
        yy=first_y+i*(38 if roomy else 34)
        d.raw(f'<g data-legend-row="{tag}" data-count="{counts[tag]}">')
        shape(d,64,yy-22,tag)
        definition='attributed' if normal and tag=='OFFICIALS' else DEFINITIONS[tag]
        text(d,100,yy,NAMES[tag],28,bold=True,narrow=not normal,width=194,role='legend')
        text(d,334,yy,str(counts[tag]),28,bold=True,narrow=not normal,width=36,anchor='end',role='legend-count')
        text(d,496,yy,definition,28,narrow=not normal,width=148,anchor='end',role='legend-definition')
        if roomy:line(d,yy+10,64,432)
        d.raw('</g>')

def world_map(d,stories,variant):
    roomy=True
    normal=variant!='H1';x,y,w,h=40,1642 if normal else 1712,416 if variant=='H7' else 480,312 if normal else 242
    d.rect(x,y,w,h,NAVY,extra='data-map="world"')
    left,top,mw,mh=x+24,y+6,w-48,266 if normal else 196
    d.rect(left,top,mw,mh,'none',extra='data-map-frame="true"')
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
    text(d,x+24,1944,'SCHEMATIC · 11 PINS' if variant=='H7' else 'SCHEMATIC · PINS NUDGED',28,WHITE,width=w-48,role='map-caption',narrow=not normal)

@lru_cache(maxsize=2)
def brief_font(size,bold=False):
    filename='ARIALNB.TTF' if bold else 'ARIALN.TTF'
    path=Path('C:/Windows/Fonts')/filename
    if not path.is_file():raise ValueError('The development renderer requires the actual Arial Narrow font: '+str(path))
    return ImageFont.truetype(str(path),size*4)

def validate_brief(brief,tag,width,number=12,variant='H3'):
    for key in ('head','why','source','source_full','field'):
        if not isinstance(brief.get(key),str) or not brief[key].strip():
            raise ValueError(f'Missing brief {key}: {number}')
    if tag not in NAMES:raise ValueError(f'Unknown brief evidence word: {tag}')
    if len(brief['why'])>60:raise ValueError(f'WHY clause exceeds60 characters: {number}')
    if variant in READABLE_VARIANTS:
        lines=readable_lines(brief,tag,number,variant)
        for value,size,bold,indent,role in lines:
            if measure(value,size,bold=bold)>width-indent:
                raise ValueError(f'Brief cannot fit at the promised fixed type size: {value}')
        return lines[0][0],lines[1][0]
    large=variant!='H1';featured=large and brief['source_id'] in FEATURED_BRIEFS
    scope='GLOBAL: ' if coverage(brief['source_id'])['band']=='GLOBAL' else ''
    label=f'{number:02d} {scope}{brief["head"]}'
    context=brief['why'] if brief['why'] in {'Thu.','Wed.','Sun.','Sat.'} else brief['why'].rstrip('.')
    why=context if featured else NAMES[tag]+' · '+context+' · '+brief['source']
    lines=[(label,36 if large else 32,True,width if large else width-34),
           (why,32 if large else 28,False,width if featured or not large else width-34)]
    if featured:lines.append((NAMES[tag]+' · '+brief['source'],32,False,width-34))
    for value,size,bold,available in lines:
        if measure(value,size,bold=bold)>available:
            raise ValueError(f'Brief cannot fit at the promised fixed type size: {value}')
    return label,why

def readable_lines(brief,tag,number,variant):
    scope='GLOBAL: ' if coverage(brief['source_id'])['band']=='GLOBAL' else ''
    head_size=44 if variant=='H6' else 40
    body_size=36 if variant=='H6' else 34
    featured=brief['source_id'] in {12,18,33}
    context=brief['why'].rstrip('.')
    lines=[(f'{number:02d} {scope}{brief["head"]}',head_size,True,0,'brief')]
    if featured:
        lines.append((context,body_size,False,0,'why'))
        if brief['source_id']==18:lines.append(('UN Palestine rapporteur',body_size,False,0,'brief-detail'))
        lines.append((NAMES[tag]+'; '+brief['source'],body_size,False,34,'brief-status'))
    else:lines.append((NAMES[tag]+'; '+context+'; '+brief['source'],body_size,False,34,'why'))
    return lines

def readable_briefs(d,stories,variant):
    pitch=1480/3;width=pitch-8
    text(d,544,1370,'16 MORE REPORTS · STATUS / CONTEXT / SOURCE',28,bold=True,width=1464,role='brief-guide')
    pairs=list(zip(stories[11:],edition_briefs(stories,variant)))
    for col,items in enumerate([pairs[:5],pairs[5:11],pairs[11:]]):
        x=544+col*pitch;yy=1422
        for s,b in items:
            validate_brief(b,s['tag'],width,s['id'],variant)
            lines=readable_lines(b,s['tag'],s['id'],variant);owner=f'story-{s["id"]}'
            d.raw(f'<g data-brief-entry="{s["id"]}" data-source-id="{s["source_id"]}">')
            for index,(value,size,bold,indent,role) in enumerate(lines):
                y=yy+44*index
                if indent:shape(d,x,y-24,s['tag'])
                text(d,x+indent,y,value,size,bold=bold,width=width-indent,owner=owner,role=role)
            d.raw('<title>'+escape(b['source_full']+' | '+NAMES[s['tag']]+' | '+b['field'])+'</title></g>')
            yy+=96+44*(len(lines)-2)

def briefs(d,stories,variant):
    if variant=='H7':return repaired_briefs(d,stories)
    if variant in READABLE_VARIANTS:return readable_briefs(d,stories,variant)
    large=variant!='H1';count=len(stories)-11;pitch=1480/3;width=pitch-16
    text(d,544,1370 if variant=='H4' else 1382,f'{count} MORE REPORTS · STATUS / CONTEXT / SOURCE',28,bold=True,width=1464,role='brief-guide')
    pairs=list(zip(stories[11:],edition_briefs(stories,variant)))
    if not large:columns=[pairs[:7],pairs[7:14],pairs[14:]]
    else:
        first=[p for p in pairs if p[0]['source_id'] in {12,13,14,15,16,18}]
        rest=[p for p in pairs if p[0]['source_id'] not in {12,13,14,15,16,18}]
        if variant=='H2':first=first[:5];rest=[p for p in pairs if p not in first]
        split=len(rest)//2;columns=[first,rest[:split],rest[split:]]
    for col,items in enumerate(columns):
        x=544+col*pitch;yy=1430 if not large else 1410 if variant=='H4' else 1422
        for s,b in items:
            featured=large and s['source_id'] in FEATURED_BRIEFS;owner=f'story-{s["id"]}'
            label,why=validate_brief(b,s['tag'],width,s['id'],variant)
            d.raw(f'<g data-brief-entry="{s["id"]}" data-source-id="{s["source_id"]}">')
            if not large:
                shape(d,x,yy-22,s['tag'])
                text(d,x+34,yy,label,32,bold=True,width=width-34,owner=owner,role='brief')
                text(d,x,yy+38,why,28,width=width,owner=owner,role='why')
            else:
                text(d,x,yy,label,36,bold=True,width=width,owner=owner,role='brief')
                if featured:
                    text(d,x,yy+40,why,32,width=width,owner=owner,role='why')
                    shape(d,x,yy+80-22,s['tag'])
                    text(d,x+34,yy+80,NAMES[s['tag']]+' · '+b['source'],32,width=width-34,owner=owner,role='brief-status')
                else:
                    shape(d,x,yy+40-22,s['tag'])
                    text(d,x+34,yy+40,why,32,width=width-34,owner=owner,role='why')
            d.raw('<title>'+escape(b['source_full']+' | '+NAMES[s['tag']]+' | '+b['field'])+'</title></g>')
            yy+=(96 if variant=='H2' else 84 if variant=='H4' else 82 if large else 78)+(40 if featured else 0)

def footer(d,variant):
    if variant=='H7':
        line(d,1956,color=INK)
        d.rect(40,1966,1968,78,'none',INK,1,extra='data-date-check="true"')
        text(d,40,1992,'DATE CHECK · 27 NOV 2026',40,width=540,role='date-check')
        text(d,580,1992,'KEY: AJ = AL JAZEERA',40,width=440,role='publisher-key')
        text(d,40,2038,'UN / AA · EXCL 26 NOV: KUWAIT / BRUSSELS / STORM / KHASAB',40,width=1450,role='date-check')
        return
    if variant in READABLE_VARIANTS:
        line(d,1956,color=INK)
        text(d,40,1992,'DATE CHECK: 27 NOV 2026 reports; older items marked. Excludes 26 NOV Kuwait, Brussels, storm, Khasab.',40,role='date-check')
        text(d,40,2038,'KEY: NHI = National Health Insurance. AJ Al Jazeera; UN UN News; AA allAfrica. No later vote results.',40,role='date-check')
        return
    line(d,1964,color=INK)
    text(d,40,1996,'DATE CHECK: 27 NOV 2026 reports. Older incidents labelled. Excludes 26 NOV Kuwait, Brussels, storm and Khasab.',34,role='date-check')
    text(d,40,2036,'KEY: NHI = National Health Insurance. AJ Al Jazeera; UN UN News; AA allAfrica. No later vote results.',34,role='date-check')

def html(variant):
    issue,stories=selected(variant);d=Cover();d.rect(0,0,2048,2048,PAPER)
    keys=('id','source_id','source','printed_source','tag','original_tag','reported','lat','lon','url','country','coverage_band','corroboration','field')
    if variant=='H7':keys+=('publisher_count','publishers','publisher_kind','evidence_facts')
    evidence=[{k:s[k] for k in keys} for s in stories]
    d.raw('<metadata id="edition-evidence" data-evidence="'+escape(json.dumps(evidence),quote=True)+'"/>')
    expected={str(s['id']):band(s) for s in stories}
    d.raw('<metadata id="coverage-evidence" data-coverage="'+escape(json.dumps(expected),quote=True)+'"/>')
    d.raw('<metadata id="country-evidence" data-countries="'+escape(json.dumps(COUNTRY_BANDS),quote=True)+'"/>')
    d.raw('<metadata id="status-evidence" data-status-ids="'+escape(json.dumps(issue['printed_status_ids']),quote=True)+'"/>')
    if variant=='H7':
        d.raw('<metadata id="clock-evidence" data-events="'+escape(json.dumps(UTC_CLOCK_EVENTS),quote=True)+'"/>')
        d.raw('<metadata id="definition-evidence" data-definitions="'+escape(json.dumps(EVIDENCE_DEFINITIONS),quote=True)+'"/>')
    major='H7' if variant=='H7' else 'H3'
    header(d,stories,major);leads(d,stories,major);cards(d,stories,major);evidence_key(d,stories,'H7' if variant=='H7' else 'H4' if variant in ('H4','H5','H6') else 'H3');world_map(d,stories,major);briefs(d,stories,variant);footer(d,variant)
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048" role="img" aria-labelledby="edition-title" data-variant="'+variant+'" data-stories="'+str(len(stories))+'">'
    svg+='<title id="edition-title">'+escape(issue['title'])+'</title>'+''.join(d.parts)+'</svg>'
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>'+escape(issue['title'])+'</title><style>html,body{margin:0;width:2048px;height:2048px;background:#F7F3EB}svg{display:block}</style></head><body>'+svg+'</body></html>'

AUDIT=r'''() => {
 const errors=[];
 const variant=document.querySelector('svg').dataset.variant;
  const texts=[...document.querySelectorAll('.audit-text')].map(el=>{const b=el.getBoundingClientRect(),[x,y,w,h]=el.dataset.bounds.split(',').map(Number),m=el.getScreenCTM();
   const corners=[[x,y],[x+w,y],[x,y+h],[x+w,y+h]].map(([xx,yy])=>({x:m.a*xx+m.c*yy+m.e,y:m.b*xx+m.d*yy+m.f}));
   const left=Math.min(...corners.map(p=>p.x)),top=Math.min(...corners.map(p=>p.y)),right=Math.max(...corners.map(p=>p.x)),bottom=Math.max(...corners.map(p=>p.y));return {
   id:el.id,text:el.textContent,owner:el.dataset.owner,role:el.dataset.role,size:+el.getAttribute('font-size'),family:el.getAttribute('font-family'),
   box:{x:b.x,y:b.y,w:b.width,h:b.height},allowed:[left,top,right-left,bottom-top]};});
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
 const expectedCount=+document.querySelector('svg').dataset.stories;
 if(evidence.length!==expectedCount||texts.filter(t=>t.role==='brief').length!==expectedCount-11||cards.length!==11)errors.push({kind:'story-count'});
 if(markers.length!==11||markers.some((m,i)=>+m.dataset.marker!==i+1))errors.push({kind:'marker-count'});
 for(const m of markers){
  const s=evidence.find(s=>s.id===+m.dataset.marker),c=m.querySelector('circle');
  if(!s||s.lat!==+m.dataset.lat||s.lon!==+m.dataset.lon)errors.push({kind:'map-coordinate-mismatch'});
  const x=+c.getAttribute('cx'),y=+c.getAttribute('cy'),r=+c.getAttribute('r');
   const frame=document.querySelector('[data-map-frame]').getBoundingClientRect();
   if(x-r<frame.x||x+r>frame.right||y-r<frame.y||y+r>frame.bottom)errors.push({kind:'marker-outside-frame'});
 }
 for(let i=0;i<markers.length;i++)for(let j=i+1;j<markers.length;j++){
  const a=markers[i].querySelector('circle'),b=markers[j].querySelector('circle');
  const gap=Math.hypot(+a.getAttribute('cx')-b.getAttribute('cx'),+a.getAttribute('cy')-b.getAttribute('cy'))-40;
  if(gap<4.95)errors.push({kind:'marker-overlap'});
 }
 const regions=texts.filter(t=>t.role==='region');
 const countryBands=JSON.parse(document.querySelector('#country-evidence').dataset.countries);
 const expectedCoverage=JSON.parse(document.querySelector('#coverage-evidence').dataset.coverage);
 const actualCounts={};
  for(const s of evidence){
  const band=countryBands[s.country];
  if(band!==s.coverage_band||band!==expectedCoverage[String(s.id)])errors.push({kind:'coverage-mismatch',id:s.id});
  actualCounts[band]=(actualCounts[band]||0)+1;
 }
  const global=texts.filter(t=>t.role==='global-coverage'),globalCount=Number(global[0]?.text.match(/^GLOBAL:\s*(\d+)/)?.[1]);
  if(regions.length!==10||regions.some(t=>t.text.includes('GLOBAL'))||global.length!==1||globalCount!==(actualCounts.GLOBAL||0)||regions.reduce((n,t)=>n+Number(t.text.match(/\d+$/)[0]),0)+globalCount!==expectedCount)errors.push({kind:'region-count'});
  for(const t of regions){const display=t.text.replace(/\s+\d+$/,''),name=({'N AMERICA':'N AMER','LAT AMERICA':'LAT AMER'})[display]||display,n=Number(t.text.match(/\d+$/)[0]);
   if(n!==(actualCounts[name]||0))errors.push({kind:'region-allocation',region:name,printed:n,actual:actualCounts[name]||0});
 }
 const lead=texts.filter(t=>t.role==='headline'&&t.owner==='story-1');
 const others=texts.filter(t=>t.role==='headline'&&['story-2','story-3'].includes(t.owner));
 const ratio=Math.max(...others.map(t=>t.size))/Math.min(...lead.map(t=>t.size));
 if(ratio>.7)errors.push({kind:'lead-hierarchy'});
 for(const s of evidence){
  const owned=texts.filter(t=>t.owner===`story-${s.id}`);
  if(!owned.some(t=>t.role==='why'))errors.push({kind:'missing-why',id:s.id});
   if(s.id<=11&&!owned.some(t=>t.role==='source'))errors.push({kind:'missing-source',id:s.id});
    if(s.id<=11&&!owned.some(t=>t.role==='source'&&t.text===(variant==='H7'?s.publisher_count+' · ':'')+s.printed_source))errors.push({kind:'source-attribution-mismatch',id:s.id});
     if(s.id>11&&!(variant==='H7'?owned.map(t=>t.text).join(' ').endsWith('; '+s.printed_source):owned.some(t=>['why','brief-status'].includes(t.role)&&t.text.endsWith((['H5','H6'].includes(variant)?'; ':' · ')+s.printed_source))))errors.push({kind:'source-attribution-mismatch',id:s.id});
  if(s.reported!=='2026-11-27'||!s.url.startsWith('https://'))errors.push({kind:'dated-source-missing',id:s.id});
   if(s.id<=11&&!owned.some(t=>t.role==='status'&&t.text===({CONFIRMED:'CONFIRMED',OFFICIAL:'OFFICIAL',OFFICIALS:'ON RECORD',REPORTED:'REPORTED',FORECAST:'FORECAST',CLAIM:'CLAIM'})[s.tag]))errors.push({kind:'evidence-word-missing',id:s.id});
    if(s.id>11&&!owned.some(t=>['brief','why','brief-status'].includes(t.role)&&t.text.includes(({OFFICIALS:'ON RECORD'})[s.tag]||s.tag)))errors.push({kind:'brief-evidence-missing',id:s.id});
    if(s.tag==='CONFIRMED'){
    const publishers=new Set((s.corroboration||[]).filter(r=>r.date==='2026-11-27'&&r.url.startsWith('https://')).map(r=>r.publisher));
    if(publishers.size<2||s.original_tag==='CLAIM')errors.push({kind:'unsubstantiated-confirmation',id:s.id});
    }
  }
  for(const s of evidence.filter(s=>s.id>11)){
   const owned=texts.filter(t=>t.owner===`story-${s.id}`);
    const joined=owned.map(t=>t.text).join(' '),large=variant!=='H1';
    if(owned.some(t=>t.family!=='Arial')||!owned.some(t=>t.role==='brief'&&t.size>=(large?36:32))||owned.some(t=>['why','brief-status'].includes(t.role)&&t.size<(large?32:28)))errors.push({kind:'brief-font-mismatch',id:s.id});
    if(['H5','H6'].includes(variant)&&owned.some(t=>(t.role==='brief'&&t.size<(variant==='H6'?44:40))||(['why','brief-status','brief-detail'].includes(t.role)&&t.size<(variant==='H6'?36:34))))errors.push({kind:'brief-font-mismatch',id:s.id});
    if(s.source_id===12&&(!/student/i.test(joined)||!joined.includes(large?'Radomir Saičić':'Saicic')||!/presiden/i.test(joined)))errors.push({kind:'brief-actor-mismatch',id:s.id});
    if(s.source_id===18&&(!joined.includes('UN urges Costa Rica')||!joined.includes(large?'to let Francesca Albanese in':'Admit Albanese')))errors.push({kind:'critical-name-missing',id:s.id});
    if(s.source_id===18&&['H5','H6'].includes(variant)&&!joined.includes('UN Palestine rapporteur'))errors.push({kind:'brief-claim-mismatch',id:s.id});
    if(s.source_id===32&&!joined.includes('Toll'))errors.push({kind:'brief-event-label-missing',id:s.id});
     if(s.source_id===27&&!joined.includes('Toll'))errors.push({kind:'brief-event-label-missing',id:s.id});
    if(s.source_id===26&&!owned.some(t=>t.role==='brief'&&t.text.includes('won’t quit')))errors.push({kind:'brief-claim-mismatch',id:s.id});
    if(s.source_id===31&&!owned.some(t=>t.role==='brief'&&t.text.includes('probe')))errors.push({kind:'brief-claim-mismatch',id:s.id});
     if(s.source_id===33&&!(variant==='H1'?joined.includes('Process only'):/process/i.test(joined)&&/reject/i.test(joined)))errors.push({kind:'brief-claim-mismatch',id:s.id});
      if(s.source_id===33&&['H5','H6'].includes(variant)&&!joined.includes('others remain'))errors.push({kind:'brief-claim-mismatch',id:s.id});
      if(variant==='H7'&&s.source_id===33&&(!joined.includes('South Africa: court rejects NHI process challenges')||!joined.includes('Other constitutional suits remain')))errors.push({kind:'brief-claim-mismatch',id:s.id});
  }
 if(!texts.some(t=>t.role==='date'&&t.text==='FRIDAY, 27 NOVEMBER 2026'))errors.push({kind:'date-missing'});
  for(const clock of (variant==='H7'?['02:21','15:30','18:00']:['01:00','02:21','13:30','18:00']))if(!texts.some(t=>t.role==='utc'&&t.text.startsWith(clock)))errors.push({kind:'utc-clock-missing',clock});
 if(evidence.find(s=>s.source_id===3)?.tag!=='CLAIM')errors.push({kind:'claim-promoted'});
 if(!document.querySelector('[data-claim-rail]'))errors.push({kind:'claim-rail-missing'});
 const links=[...document.querySelectorAll('[data-timeline-story]')];
  const expectedClocks=variant==='H7'?{'02:21':[9,'Seoul report','publication'],'15:30':[3,'JPost posted','publication'],'18:00':[2,'NYSE close','market-close'],'':[1,'NZ count','date-only']}:{'01:00':[1,'NZ count','release'],'02:21':[9,'Seoul report','publication'],'13:30':[3,'Hormuz report','publication'],'18:00':[2,'NYSE close','market-close']};
 if(links.length!==4||!document.querySelector('[data-timeline="independent"]'))errors.push({kind:'timeline-missing'});
 for(const el of links){const target=evidence.find(s=>s.id===+el.dataset.timelineStory),expected=expectedClocks[el.dataset.clock],sid=expected?.[0];
  if(!target||!expected||target.source_id!==sid||+el.dataset.sourceId!==sid||!el.textContent.includes('['+String(target.id).padStart(2,'0')+']')||!el.textContent.includes(expected[1])||!el.textContent.includes(el.dataset.clock)||el.dataset.eventKind!==expected[2])errors.push({kind:'timeline-link-mismatch'});
 }
 const timeline=document.querySelector('[data-timeline]'),metrics=document.querySelector('[data-metrics-strip]');
 if(timeline&&metrics&&timeline.getBoundingClientRect().y-metrics.getBoundingClientRect().bottom<8)errors.push({kind:'timeline-metric-conflation'});
  const units=[...document.querySelectorAll('[data-death-unit]')];
  if(units.length!==14||units.filter(e=>e.dataset.group==='Darfur').length!==12||units.filter(e=>e.dataset.group==='Kordofan').length!==2)errors.push({kind:'toll-unit-mismatch'});
  const chamber=document.querySelector('[data-seat-chart]'),seats=[...document.querySelectorAll('[data-seat]')];
  if(!chamber||seats.length!==130||new Set(seats.map(e=>e.dataset.seat)).size!==130||seats.filter(e=>e.dataset.coalition==='true').length!==65||seats.filter(e=>e.dataset.coalition==='false').length!==65)errors.push({kind:'seat-count-mismatch'});
  if(chamber){
   const cx=+chamber.dataset.centerX;
   for(const e of seats){const x=+e.getAttribute('cx'),y=+e.getAttribute('cy'),r=+e.getAttribute('r');
    if(x-r<+chamber.dataset.left||x+r>+chamber.dataset.right||y-r<+chamber.dataset.top||y+r>+chamber.dataset.bottom)errors.push({kind:'seat-outside-chart'});
    if((e.dataset.coalition==='true')!==(x<cx))errors.push({kind:'seat-side-mismatch'});
    const b=e.getBoundingClientRect();
    if(texts.some(t=>t.owner==='story-2'&&Math.min(t.box.x+t.box.w,b.right)-Math.max(t.box.x,b.x)>.1&&Math.min(t.box.y+t.box.h,b.bottom)-Math.max(t.box.y,b.y)>.1))errors.push({kind:'seat-text-overlap'});
   }
   for(let i=0;i<seats.length;i++)for(let j=i+1;j<seats.length;j++)if(Math.hypot(+seats[i].getAttribute('cx')-seats[j].getAttribute('cx'),+seats[i].getAttribute('cy')-seats[j].getAttribute('cy'))<+seats[i].getAttribute('r') + +seats[j].getAttribute('r'))errors.push({kind:'seat-overlap'});
  }
  if(!texts.some(t=>t.text.includes('Lusail'))||!texts.some(t=>t.text.includes('OPEC+')))errors.push({kind:'critical-name-missing'});
  if(!texts.some(t=>t.text.includes('SUDAN · SUBSAHARA')))errors.push({kind:'explicit-sudan-band-missing'});
  if(texts.some(t=>t.text==='‘FRIEND’'))errors.push({kind:'unexplained-kyiv-callout'});
  const shapeElements=[...document.querySelectorAll('[data-status-shape]')];
   const expectedSymbols={CONFIRMED:'square',OFFICIAL:'diamond',OFFICIALS:'cross',REPORTED:'circle',FORECAST:'strip',CLAIM:'double-ring'};
   const expectedSignatures={CONFIRMED:'rect:24:24',OFFICIAL:'polygon:12,0 24,12 12,24 0,12',OFFICIALS:'path:2:2:4',REPORTED:'circle:10',FORECAST:'rect:24:6',CLAIM:'circle:10.5|circle:5.5'};
   const primitiveSignature=e=>{const tag=e.tagName.toLowerCase();
    if(tag==='rect')return `rect:${e.getAttribute('width')*1}:${e.getAttribute('height')*1}`;
    if(tag==='circle')return `circle:${e.getAttribute('r')*1}`;
    if(tag==='polygon')return 'polygon:'+e.getAttribute('points').trim().split(/\s+/).map(p=>p.split(',').map(Number).join(',')).join(' ');
    if(tag==='path'){const d=e.getAttribute('d');return `path:${(d.match(/\bM\b/g)||[]).length}:${(d.match(/\bL\b/g)||[]).length}:${e.getAttribute('stroke-width')*1}`;}
    return tag;};
   const shapeSignature=el=>[...el.children].map(primitiveSignature).join('|');
   if(new Set(shapeElements.map(e=>e.dataset.statusShape)).size!==6||shapeElements.some(e=>e.children.length!==(e.dataset.statusShape==='CLAIM'?2:1)||e.dataset.symbol!==expectedSymbols[e.dataset.statusShape]||shapeSignature(e)!==expectedSignatures[e.dataset.statusShape]))errors.push({kind:'status-shapes-not-unique'});
   for(const g of shapeElements){
    const matrix=g.transform.baseVal.consolidate()?.matrix;
    if(!matrix||Math.abs(matrix.a-1)>1e-7||Math.abs(matrix.d-1)>1e-7)errors.push({kind:'status-scale-mismatch',status:g.dataset.statusShape});
    for(const e of g.children){const style=getComputedStyle(e),paint=(style.fill==='none'?style.stroke:style.fill).replace(/\s/g,'');
      if(!['rgb(22,22,22)','rgb(255,255,255)'].includes(paint))errors.push({kind:'status-color-conflict',status:g.dataset.statusShape,color:paint});
      if(g.dataset.statusShape==='CONFIRMED'&&(style.fill.replace(/\s/g,'')!=='rgb(22,22,22)'||style.stroke!=='none'))errors.push({kind:'status-shapes-not-unique'});
     if(g.dataset.statusShape==='CLAIM'&&(style.fill!=='none'||e.getAttribute('stroke-width')!=='3'))errors.push({kind:'status-shapes-not-unique'});
    }
   }
   for(const c of cards){const b=c.getBoundingClientRect(),s=evidence.find(e=>e.id===+c.dataset.card);
    const owned=shapeElements.filter(el=>{const r=el.getBoundingClientRect();return r.x>=b.x&&r.right<=b.right&&r.y>=b.y&&r.bottom<=b.bottom;});
    if(owned.length!==1||owned[0].dataset.statusShape!==s.tag)errors.push({kind:'status-shape-missing',id:s.id});
   }
   const rows=[...document.querySelectorAll('[data-legend-row]')],statusCounts={};
   for(const s of evidence)statusCounts[s.tag]=(statusCounts[s.tag]||0)+1;
   const names={CONFIRMED:'CONFIRMED',OFFICIAL:'OFFICIAL',OFFICIALS:'ON RECORD',REPORTED:'REPORTED',FORECAST:'FORECAST',CLAIM:'CLAIM'};
   if(rows.length!==6||new Set(rows.map(e=>e.dataset.legendRow)).size!==6||Object.keys(names).some(tag=>!rows.some(r=>r.dataset.legendRow===tag&&r.querySelector('[data-role=legend]')?.textContent===names[tag]&&r.querySelector('[data-role=legend-definition]'))))errors.push({kind:'status-legend-incomplete'});
   const legendCounts={};
   for(const r of rows){const tag=r.dataset.legendRow,n=Number(r.querySelector('[data-role=legend-count]')?.textContent);legendCounts[tag]=n;
    if(n!==(statusCounts[tag]||0)||Number(r.dataset.count)!==n)errors.push({kind:'legend-count-mismatch',status:tag,printed:n,actual:statusCounts[tag]||0});
   }
   if(Object.values(legendCounts).reduce((a,b)=>a+b,0)!==expectedCount)errors.push({kind:'legend-count-mismatch'});
   for(const s of evidence.filter(s=>s.id>11)){
    const entry=document.querySelector(`[data-brief-entry="${s.id}"]`),marks=entry?[...entry.querySelectorAll('[data-status-shape]')]:[];
    if(marks.length!==1||marks[0].dataset.statusShape!==s.tag)errors.push({kind:'status-shape-missing',id:s.id});
   }
  for(const s of evidence.filter(s=>[16,17,28].includes(s.source_id))){
   const owned=texts.filter(t=>t.owner===`story-${s.id}`);
    if(!owned.some(t=>t.role==='brief'&&t.text.includes('GLOBAL:')))errors.push({kind:'global-tag-missing',id:s.id});
  }
  if(!texts.some(t=>t.role==='guide'&&t.text==='Match map pins to stories.'))errors.push({kind:'reading-guide-missing'});
    if(!texts.some(t=>t.role==='edition-count'&&t.text.startsWith(expectedCount+' STORIES')&&t.text.includes('11 SCENES')))errors.push({kind:'edition-claim-mismatch'});
   const fieldCount=new Set(evidence.map(s=>s.field)).size;
   if(texts.some(t=>/\b\d+\s+FIELDS\b/.test(t.text)))errors.push({kind:'unverifiable-field-claim'});
   if(document.querySelector('[data-metrics-strip]')||texts.some(t=>t.role==='metric'))errors.push({kind:'redundant-metrics'});
   const printedStatusIds=Object.fromEntries(Object.keys(names).map(k=>[k,[]]));
   for(const s of evidence){
    const owned=texts.filter(t=>t.owner===`story-${s.id}`&&(['status','brief','brief-status'].includes(t.role)||(s.id>11&&t.role==='why')));
    const matches=Object.entries(names).filter(([k,v])=>owned.some(t=>new RegExp('\\b'+v+'\\b').test(t.text)));
    if(matches.length!==1||matches[0][0]!==s.tag)errors.push({kind:'printed-status-mismatch',id:s.id});
    if(matches.length===1)printedStatusIds[matches[0][0]].push(s.id);
   }
   for(const tag of Object.keys(names))if(printedStatusIds[tag].length!==legendCounts[tag])errors.push({kind:'legend-count-mismatch',status:tag});
   const statusLedger=document.querySelector('#status-evidence');
   if(!statusLedger)errors.push({kind:'status-ledger-missing'});
   else{
    const expectedIds=JSON.parse(statusLedger.dataset.statusIds);
    if(Object.keys(expectedIds).length!==Object.keys(names).length||Object.keys(names).some(tag=>JSON.stringify(expectedIds[tag])!==JSON.stringify(printedStatusIds[tag])))errors.push({kind:'status-ledger-mismatch'});
   }
   if(!texts.some(t=>t.role==='folio'&&t.text.includes('FOLIO 01')&&t.text.includes('FREE')))errors.push({kind:'folio-missing'});
   const lower=texts.filter(t=>['brief','brief-guide','legend','legend-count','legend-definition','legend-title','date-check','map-caption','pin'].includes(t.role)||(t.role==='why'&&Number(t.owner.split('-')[1])>11));
    if(variant!=='H1'&&lower.some(t=>t.size<28))errors.push({kind:'lower-font-floor'});
    if(texts.some(t=>t.role==='date-check'&&(t.size<34||t.family!=='Arial')))errors.push({kind:'footer-font-floor'});
     if(['H5','H6','H7'].includes(variant)&&texts.some(t=>t.role==='date-check'&&t.size<40))errors.push({kind:'footer-font-floor'});
   if(texts.filter(t=>t.role==='date-check').length!==2)errors.push({kind:'date-check-missing'});
   if(texts.some(t=>/OPEQ|LISSAIL|LUSSAIL|Numbers navigate/.test(t.text)))errors.push({kind:'misleading-label'});
   const scoreBars=[...document.querySelectorAll('[data-score-value]')];
   if(scoreBars.length!==2||scoreBars[0].dataset.scoreValue!=='44'||scoreBars[1].dataset.scoreValue!=='18'||scoreBars.some(e=>e.dataset.scoreOrigin!=='0')||Math.abs(+scoreBars[0].getAttribute('width')/+scoreBars[1].getAttribute('width')-44/18)>.002||!texts.some(t=>t.role==='score-label'&&t.text==='44')||!texts.some(t=>t.role==='score-label'&&t.text==='18'))errors.push({kind:'score-encoding-mismatch'});
   let statusCensusErrors=null,publisherCensusErrors=null,clockEvidenceErrors=null,spellingErrors=null;
   const publisherDistribution={},expectedPublisherDistribution={};let publisherCredits=0;
   if(variant==='H7'){
   const order=['FORECAST','CLAIM','OFFICIAL','CONFIRMED','OFFICIALS','REPORTED'];
   for(const s of evidence){const f=s.evidence_facts||{},test={FORECAST:f.future,CLAIM:f.claim,OFFICIAL:f.primary,CONFIRMED:f.independent,OFFICIALS:f.statement,REPORTED:true};
    if(order.find(k=>test[k])!==s.tag)errors.push({kind:'ordered-evidence-mismatch',id:s.id});
    if(!Array.isArray(s.publishers)||new Set(s.publishers).size!==s.publisher_count||s.publisher_count<1)errors.push({kind:'publisher-count-mismatch',id:s.id});
    const owned=texts.filter(t=>t.owner===`story-${s.id}`);
    if(s.id<=11&&!owned.some(t=>t.role==='source'&&t.text.startsWith(s.publisher_count+' · ')))errors.push({kind:'publisher-count-missing',id:s.id});
     if(s.id>11&&!owned.some(t=>['why','brief-status'].includes(t.role)&&new RegExp('(?:^|/ )'+s.publisher_count+'(?:-|\\s*·\\s*| OUTLETS · )'+names[s.tag]).test(t.text)))errors.push({kind:'publisher-count-missing',id:s.id});
    if(s.id>11&&owned.some(t=>t.family!=='Arial'||((t.role==='brief'||t.role==='brief-continuation')?t.size<40:t.size<34)))errors.push({kind:'repair-font-floor',id:s.id});
   }
   const costa=evidence.find(s=>s.source_id===18),turtle=evidence.find(s=>s.source_id===29);
   if(!texts.some(t=>t.owner===`story-${costa.id}`&&t.text==='COSTA RICA · LAT AMERICA'))errors.push({kind:'costa-band-missing'});
   if(!texts.some(t=>t.owner===`story-${turtle.id}`&&t.text==='Reported 27 Nov; seizure earlier'))errors.push({kind:'turtle-date-missing'});
     if(!texts.some(t=>t.text==='DATE CHECK · 27 NOV 2026')||!texts.some(t=>t.text.includes('EXCL 26 NOV: KUWAIT'))||texts.some(t=>t.text==='Prior.'))errors.push({kind:'report-date-rule-missing'});
     if(!texts.some(t=>t.owner==='story-4'&&t.text.includes('2 OUTLETS · CLAIM'))||!texts.some(t=>t.owner==='story-15'&&t.text==='1-OFFICIAL'))errors.push({kind:'two-axis-example-missing'});
     const exactCopy=[
      ['story-11','scene-label','11  Lusail, Qatar'],
      ['story-1','label','12 E. Darfur'],
      ['story-1','label','2 W. Kordofan'],
      ['story-12','brief-status','2-CONFIRMED; Al Jazeera /'],
      ['story-28','why','Reported 27 Nov; seizure earlier']
     ];
     for(const [owner,role,value] of exactCopy)if(!texts.some(t=>t.owner===owner&&t.role===role&&t.text.includes(value)))
      errors.push({kind:'story-copy-mismatch',owner,role,value});
     for(const s of evidence.filter(s=>s.id>11)){
      const prefix=`${s.publisher_count}-${names[s.tag]}`;
      const owned=texts.filter(t=>t.owner===`story-${s.id}`&&['why','brief-status'].includes(t.role));
      if(!owned.some(t=>t.text.includes(prefix)))errors.push({kind:'brief-status-format-mismatch',id:s.id,prefix});
     }
    const statusDiscrepancies=[],publisherDiscrepancies=[];
    const categoryPattern='CONFIRMED|OFFICIAL|ON RECORD|REPORTED|FORECAST|CLAIM';
    for(const s of evidence){
     const owned=texts.filter(t=>t.owner===`story-${s.id}`);
     let printedCount=null,printedWords=[];
     if(s.id<=11){
      const sourceRows=owned.filter(t=>t.role==='source');
      const match=sourceRows.length===1?sourceRows[0].text.match(/^(\d+)\s*·\s*/):null;
      if(match)printedCount=+match[1];
      printedWords=owned.filter(t=>t.role==='status').map(t=>t.text);
     }else{
      const meta=owned.filter(t=>['why','brief-status','brief-source'].includes(t.role)).map(t=>t.text).join(' ');
       const matches=[...meta.matchAll(new RegExp('(?:^|/\\s*|\\s)(\\d+)\\s*(?:-|·|OUTLETS\\s*·)','g'))];
      if(matches.length===1)printedCount=+matches[0][1];
      printedWords=[...meta.matchAll(new RegExp('\\b('+categoryPattern+')\\b','g'))].map(m=>m[1]);
     }
     if(printedWords.length!==1||printedWords[0]!==names[s.tag])statusDiscrepancies.push(s.id);
     if(printedCount!==s.publisher_count)publisherDiscrepancies.push(s.id);
     if(printedCount!==null){publisherDistribution[printedCount]=(publisherDistribution[printedCount]||0)+1;publisherCredits+=printedCount;}
     expectedPublisherDistribution[s.publisher_count]=(expectedPublisherDistribution[s.publisher_count]||0)+1;
    }
    for(const tag of Object.keys(names))if(printedStatusIds[tag].length!==legendCounts[tag])statusDiscrepancies.push('legend:'+tag);
    if(Object.values(publisherDistribution).reduce((a,b)=>a+b,0)!==expectedCount)publisherDiscrepancies.push('row-total');
    for(const count of new Set([...Object.keys(publisherDistribution),...Object.keys(expectedPublisherDistribution)]))if(publisherDistribution[count]!==expectedPublisherDistribution[count])publisherDiscrepancies.push('distribution:'+count);
    statusCensusErrors=statusDiscrepancies.length;publisherCensusErrors=publisherDiscrepancies.length;
    if(statusCensusErrors)errors.push({kind:'status-column-census',discrepancies:statusDiscrepancies});
    if(publisherCensusErrors)errors.push({kind:'publisher-column-census',discrepancies:publisherDiscrepancies});
    const clockErrors=[],clockNode=document.querySelector('#clock-evidence');
    const events=clockNode?JSON.parse(clockNode.dataset.events):[];
    if(events.length!==4||!texts.some(t=>t.role==='utc-title'&&t.text==='UTC CLOCK'))clockErrors.push('clock-header-or-ledger');
    for(let i=0;i<events.length;i++){
     const event=events[i],el=links[i],story=evidence.find(s=>s.source_id===event.source_id);
     if(!el||!story||+el.dataset.sourceId!==event.source_id||el.dataset.precision!==event.precision)clockErrors.push('link:'+event.source_id);
     if(event.timestamp){
      const date=new Date(event.timestamp),utc=Number.isNaN(date.valueOf())?'':date.toISOString();
      if(!/(?:Z|[+-]\d{2}:\d{2})$/.test(event.timestamp))clockErrors.push('offset-missing:'+event.source_id);
      if(!event.checked||utc.slice(0,10)!=='2026-11-27'||utc.slice(11,16)!==event.clock||el?.dataset.clock!==event.clock||!el?.textContent.startsWith(event.clock+' '))clockErrors.push('conversion:'+event.source_id);
     }else if(event.clock!==null||event.precision!=='date-only'||el?.dataset.clock!==''||!el?.textContent.startsWith('DATE ONLY · NZ count'))clockErrors.push('unverified-minute:'+event.source_id);
    }
    if(texts.some(t=>t.role==='utc'&&/01:00|13:30/.test(t.text)))clockErrors.push('obsolete-minute');
    clockEvidenceErrors=clockErrors.length;
    if(clockEvidenceErrors)errors.push({kind:'clock-evidence-mismatch',discrepancies:clockErrors});
    const correctOpec=texts.filter(t=>t.owner===`story-${evidence.find(s=>s.source_id===16).id}`&&t.role==='brief'&&/\bOPEC\+(?:\s|$)/.test(t.text));
    const correctLusail=texts.filter(t=>t.owner==='story-11'&&t.role==='headline'&&t.text==='at Lusail, Qatar');
    spellingErrors=(correctOpec.length!==1?1:0)+(correctLusail.length!==1?1:0)+(texts.some(t=>/OPEQ|OPEK|LUSSAIL|LISSAIL/i.test(t.text))?1:0);
    if(spellingErrors)errors.push({kind:'protected-spelling-mismatch'});
    const definitionNode=document.querySelector('#definition-evidence');
    const definitions=definitionNode?JSON.parse(definitionNode.dataset.definitions):{};
    if(definitions.CONFIRMED!=='Two or more independent outlets corroborate the fact; repeated claims remain CLAIM.'||definitions.OFFICIAL!=='Account supported by an inspected primary record; independent corroboration is not implied.')errors.push({kind:'definition-conflated'});
    for(const value of ['CONFIRMED: 2+ independent','outlets corroborate the fact.','CLAIM may have 2+ outlets','when still unverified.'])if(!texts.some(t=>t.role==='evidence-definition'&&t.text===value))errors.push({kind:'definition-legend-missing',text:value});
     if(!texts.some(t=>t.role==='publisher-key'&&t.text==='KEY: AJ = AL JAZEERA'&&t.size>=40))errors.push({kind:'publisher-key-missing'});
   }
  return {pass:errors.length===0,errors,texts,textCount:texts.length,storyCount:evidence.length,cardCount:cards.length,
 markerCount:markers.length,minimumFinalFont:Math.min(...texts.map(t=>t.size))/2,leadRatio:ratio,minimumImageHeadlineGap,
 regionCount:regions.length,regionCounts:actualCounts,briefCount:texts.filter(t=>t.role==='brief').length,
  timelineLinks:links.length,tollUnits:units.length,seatCount:seats.length,coalitionSeats:seats.filter(e=>e.dataset.coalition==='true').length,
   minimumFinalBriefFont:Math.min(...texts.filter(t=>t.role==='brief').map(t=>t.size))/2,
    minimumFinalLowerFont:Math.min(...lower.map(t=>t.size))/2,fieldCount,statusCounts,legendCounts,printedStatusIds,legendRows:rows.length,statusShapes:shapeElements.length,
    statusCensusErrors,publisherCensusErrors,clockEvidenceErrors,spellingErrors,publisherDistribution,publisherCredits};
}'''

def compact_png_losslessly(raw):
    """Recompress identical PNG scanlines; this never quantizes or resizes pixels."""
    if len(raw)<900000:return raw
    import zopfli.zlib
    chunks=[];offset=8
    while offset<len(raw):
        size=struct.unpack('>I',raw[offset:offset+4])[0]
        chunks.append((raw[offset+4:offset+8],raw[offset+8:offset+8+size]));offset+=size+12
    scanlines=zlib.decompress(b''.join(data for kind,data in chunks if kind==b'IDAT'))
    compressed=zopfli.zlib.compress(scanlines,numiterations=15)
    if zlib.decompress(compressed)!=scanlines:raise ValueError('Lossless scanline identity failed')
    packed=[raw[:8]];written=False
    for kind,data in chunks:
        if kind==b'IDAT':
            if written:continue
            data=compressed;written=True
        packed.append(struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff))
    result=b''.join(packed)
    return result if len(result)<len(raw) else raw

def render(name,variant,output):
    work=ROOT/'.makefun-kit'/'layout-audits'/name;work.mkdir(parents=True,exist_ok=True)
    path=work/'edition.html';path.write_text(html(variant),encoding='utf-8');hashes=[];reports=[]
    with sync_playwright() as pw:
        for run in (1,2):
            browser=pw.chromium.launch(executable_path=browser_path(),headless=True,args=['--disable-gpu','--font-render-hinting=none'])
            page=browser.new_page(viewport={'width':2048,'height':2048},device_scale_factor=1,locale='en-GB',timezone_id='UTC')
            errors=[];requests=[];page.on('pageerror',lambda err:errors.append(str(err)))
            page.on('request',lambda request:requests.append(request.url) if request.url.startswith(('https:','http:')) else None)
            page.goto(path.as_uri());page.evaluate('document.fonts.ready');report=page.evaluate(AUDIT)
            report['consoleErrors']=errors;report['networkRequests']=requests;report['pass']=report['pass'] and not errors and not requests
            (work/f'geometry-{run}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
            page.screenshot(path=str(work/f'master-{run}.png'));browser.close()
            if not report['pass']:print(json.dumps(report['errors'],indent=2,ensure_ascii=True));raise ValueError('Geometry gate failed')
            im=Image.open(work/f'master-{run}.png').convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
            final=work/f'entry-{run}.png';im.save(final,optimize=True,compress_level=9)
            final.write_bytes(compact_png_losslessly(final.read_bytes()))
            im.resize((300,300),Image.Resampling.LANCZOS).save(work/f'thumbnail-{run}.png')
            hashes.append(hashlib.sha256(final.read_bytes()).hexdigest());reports.append(report)
    if hashes[0]!=hashes[1]:raise ValueError('Non-deterministic renders')
    raw=(work/'entry-1.png').read_bytes()
    if len(raw)>=900000:raise ValueError('PNG over size budget')
    output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(raw)
    result={'pass':True,'variant':variant,'bytes':len(raw),'sha256':hashes[0],'repeatSha256':hashes[1],
      'minimumFinalFont':reports[0]['minimumFinalFont'],'textCount':reports[0]['textCount'],'stories':reports[0]['storyCount'],'scenes':11,
      'briefs':reports[0]['briefCount'],'regions':reports[0]['regionCount'],'markers':11,'leadRatio':reports[0]['leadRatio'],
      'regionCounts':reports[0]['regionCounts'],'timelineLinks':reports[0]['timelineLinks'],'tollUnits':reports[0]['tollUnits']}
    result['minimumImageHeadlineGap']=reports[0]['minimumImageHeadlineGap']
    result.update(seatCount=reports[0]['seatCount'],coalitionSeats=reports[0]['coalitionSeats'],
                  minimumFinalBriefFont=reports[0]['minimumFinalBriefFont'],minimumFinalLowerFont=reports[0]['minimumFinalLowerFont'],
                   fields=reports[0]['fieldCount'],statusCounts=reports[0]['statusCounts'],legendCounts=reports[0]['legendCounts'],printedStatusIds=reports[0]['printedStatusIds'],legendRows=reports[0]['legendRows'],statusShapes=reports[0]['statusShapes'])
    for key in ('statusCensusErrors','publisherCensusErrors','clockEvidenceErrors','spellingErrors','publisherDistribution','publisherCredits'):result[key]=reports[0][key]
    with zipfile.ZipFile(work/'candidate-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for name in ['build_cover.py','editorial_data.py','make_artwork.py','cartography.py','stories.json','issue.json']:archive.write(ROOT/name,name)
    (work/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2));return result

def main():
    global ACTIVE_VARIANT,REPAIR_LAYOUT
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pass-name',default='C18-BEST')
    p.add_argument('--variant',choices=['H1','H2','H3','H4','H5','H6','H7'],default=ACTIVE_VARIANT);p.add_argument('--output',type=Path,default=ROOT/'entry.png')
    p.add_argument('--layout',choices=['anchor','compact'],default=REPAIR_LAYOUT)
    a=p.parse_args();ACTIVE_VARIANT=a.variant;REPAIR_LAYOUT=a.layout;render(a.pass_name,a.variant,a.output.resolve())

if __name__=='__main__':main()
