"""Explicit geography and compact, attributed Friday briefs.

Countries classify coverage, never the latitude of a displaced label. Global
agency outlooks do not become European events because their offices are there.
This edition prints Sudan explicitly in the SUBSAHARA band so the chip
taxonomy is readable rather than leaving Darfur's regional label to inference.
Every source ID refers to the unchanged 38-story research archive.
"""

COUNTRIES={1:'NZ',2:'US',3:'IR',4:'CN',5:'SD',6:'UA',7:'JP',8:'IN',9:'KR',10:'AU',11:'QA',
           12:'RS',13:'AU',14:'TW',15:'DE',16:'GLOBAL',17:'GLOBAL',18:'CR',19:'US',20:'ES',
           21:'TW',22:'PL',23:'CN',24:'PK',25:'GLOBAL',26:'PH',27:'NG',28:'GLOBAL',29:'NL',
           30:'IN',31:'TH',32:'NE',33:'ZA',34:'IN',35:'ZW',36:'EG',37:'ZA',38:'ZA'}
COUNTRY_BANDS={'NZ':'OCEANIA','AU':'OCEANIA','US':'N AMER','CR':'LAT AMER',
               'IR':'MID EAST','QA':'MID EAST','CN':'E ASIA','JP':'E ASIA','KR':'E ASIA','TW':'E ASIA',
                'SD':'SUBSAHARA','EG':'N AFRICA','NE':'SUBSAHARA','NG':'SUBSAHARA','ZW':'SUBSAHARA','ZA':'SUBSAHARA',
               'UA':'EUROPE','RS':'EUROPE','DE':'EUROPE','ES':'EUROPE','PL':'EUROPE','NL':'EUROPE',
               'IN':'S ASIA','PK':'S ASIA','PH':'SE ASIA','TH':'SE ASIA','GLOBAL':'GLOBAL'}
GLOBAL_REASONS={16:'OPEC+ output outlook covers multiple producing countries; Vienna is the reporting location, not the event region.',
                17:'FAO-WFP hunger outlook spans multiple countries; Rome is agency headquarters.',
                25:'Previously unreported cross-border pressure on OPEC members.',
                28:'UNHCR shelter closures span multiple countries; Geneva is agency headquarters.'}
GEOGRAPHY_SOURCE='https://unstats.un.org/unsd/methodology/m49/overview'

CONFIRMED={2:[
 {'publisher':'Reuters','date':'2026-11-27',
  'url':'https://www.reuters.com/business/wall-st-futures-surge-investors-return-holiday-2026-11-27',
  'verification':'Preserved dated Reuters evidence from stories.json; direct page currently requires authorization.'},
 {'publisher':'Associated Press','date':'2026-11-27',
  'url':'https://www.wral.com/news/ap/04dab-how-major-us-stock-indexes-fared-friday-11-27-2026/',
  'verification':'AP wire byline and Friday closing levels checked: S&P 500 +114.71 to 7297.49; Nasdaq +543.70 to 24129.50.'}
]}

BRIEFS=[
 {'source_id':12,'head':'Students name Saičić','why':'Serbia vote.','source':'AJ','source_full':'Al Jazeera','field':'Elections'},
 {'source_id':13,'head':'Australia: AI warning','why':'Buyer risk.','source':'ACCC','source_full':'ACCC','field':'Consumer affairs'},
 {'source_id':14,'head':'Taiwan GDP 13.28%','why':'AI-led.','source':'Reuters','source_full':'Reuters','field':'Economy'},
 {'source_id':15,'head':'Germany OKs €556bn','why':'2027 budget.','source':'DW','source_full':'DW','field':'Fiscal policy'},
 {'source_id':16,'head':'OPEC+ output steady','why':'Q1 outlook.','source':'Reuters','source_full':'Reuters','field':'Energy'},
 {'source_id':18,'head':'Costa Rica entry ban','why':'UN appeal.','source':'UN','source_full':'UN News','field':'Human rights'},
 {'source_id':19,'head':'Sources: USAF hack','why':'Cloud hack.','source':'Reuters','source_full':'Reuters','field':'Cybersecurity'},
 {'source_id':26,'head':'Philippine VP stays','why':'Verdict due.','source':'Reuters','source_full':'Reuters','field':'Politics'},
 {'source_id':32,'head':'13 Niger troops die','why':'Thu attack.','source':'Reuters','source_full':'Reuters / ministry','field':'Conflict'},
 {'source_id':36,'head':'Cairo crash arrest','why':'Prior crash.','source':'allAfrica','source_full':'allAfrica','field':'Justice'},
 {'source_id':17,'head':'16 hunger hotspots','why':'Food risk.','source':'UN News','source_full':'UN News / FAO-WFP','field':'Food security'},
 {'source_id':20,'head':'Spain campaign ends','why':'Sun vote.','source':'Reuters','source_full':'Reuters','field':'Elections'},
 {'source_id':21,'head':'Taiwan rallies end','why':'Sat vote.','source':'Reuters','source_full':'Reuters','field':'Elections'},
 {'source_id':22,'head':'Poland inks AI deal','why':'$300m.','source':'Reuters','source_full':'Reuters','field':'Defence technology'},
 {'source_id':27,'head':'Nigeria: 17 killed','why':'Wed attack.','source':'Reuters','source_full':'Reuters / police','field':'Conflict'},
 {'source_id':28,'head':'UN shelters close','why':'Aid cuts.','source':'UNHCR','source_full':'Reuters / UNHCR','field':'Humanitarian aid'},
 {'source_id':29,'head':'Dutch turtles seized','why':'26 last week.','source':'NVWA','source_full':'Reuters / NVWA','field':'Conservation'},
 {'source_id':35,'head':'Zimbabwe cargo plan','why':'$1.3bn hub.','source':'allAfrica','source_full':'allAfrica','field':'Infrastructure'}
]

def coverage(source_id):
    country=COUNTRIES[source_id]
    return {'country':country,'band':COUNTRY_BANDS[country],
             'reason':GLOBAL_REASONS.get(source_id,'Country-based coverage; this edition prints Sudan in SUBSAHARA and Egypt in N AFRICA.')}

def evidence_tag(story):
    records=CONFIRMED.get(story['source_id'],[])
    publishers={r['publisher'] for r in records if r['date']=='2026-11-27' and r['url'].startswith('https://')}
    return 'CONFIRMED' if len(publishers)>=2 and story['tag']!='CLAIM' else story['tag']
