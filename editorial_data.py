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
 ],6:[
  {'publisher':'Associated Press','date':'2026-11-27',
   'url':'https://apnews.com/article/russia-ukraine-war-zelenskyy-trump-putin-d891149b4cbd6521b83096a32bd5e53d',
   'verification':'AP reports Zelenskyy questioning Trump\'s description of Putin.'},
  {'publisher':'BBC','date':'2026-11-27',
   'url':'https://www.bbc.com/news/articles/c820q9wgrpyyo',
   'verification':'BBC interview report covers the same Trump–Putin friend remark and Zelenskyy response.'}
 ],12:[
  {'publisher':'Associated Press','date':'2026-11-27',
   'url':'https://apnews.com/article/serbia-presidential-election-saicic-vucic-sns-students-2ee786fa0cf7d789f6e5388c92909c34',
   'verification':'AP reports the student movement named chemistry professor Radomir Saicic as its candidate for the 27 December vote.'},
  {'publisher':'Deutsche Welle','date':'2026-11-27',
   'url':'https://www.dw.com/en/serbias-student-list-runs-chemistry-professor-radomir-saicic-for-president/a-80078700',
   'verification':'DW independently reports the same student-led nomination.'},
  {'publisher':'N1','date':'2026-11-27',
   'url':'https://n1info.rs/english/news/academician-radomir-saicic-named-student-movement-candidate-for-serbian-president/',
   'verification':'Full page checked in cycle15: N1 Belgrade, 27 November 2026 12:24, names Radomir Saicic; image alt text uses Radomir Saičić. Student movement nomination is for the 27 December presidential election.'}
 ],15:[
  {'publisher':'Deutsche Welle','date':'2026-11-27',
   'url':'https://www.dw.com/en/germany-news-lawmakers-approve-debt-laden-2027-budget/live-80071074',
   'verification':'DW reports Bundestag approval of the €556bn 2027 budget.'},
  {'publisher':'Reuters','date':'2026-11-27',
   'url':'https://www.reuters.com/world/german-lower-house-parliament-passes-2027-budget-2026-11-27/',
   'verification':'Reuters separately reports Bundestag passage of the €556bn budget.'}
 ]}

BRIEFS=[
  {'source_id':12,'head':'Serb students back Saicic','why':'Presidential bid.','source':'AJ / N1','source_full':'Al Jazeera / N1','field':'Elections'},
  {'source_id':13,'head':'AI shopping warning','why':'Check advice.','source':'ACCC','source_full':'ACCC','field':'Consumer affairs'},
  {'source_id':14,'head':'Taiwan GDP +13.28%','why':'AI-led.','source':'Reuters','source_full':'Reuters','field':'Economy'},
  {'source_id':15,'head':'Germany OKs €556bn','why':'2027 budget.','source':'DW','source_full':'DW / Reuters','field':'Fiscal policy'},
  {'source_id':16,'head':'OPEC+ hold','why':'Q1 outlook.','source':'Reuters','source_full':'Reuters','field':'Energy'},
  {'source_id':18,'head':'UN urges Costa Rica','why':'Admit Albanese.','source':'UN','source_full':'UN News','field':'Human rights'},
  {'source_id':19,'head':'Sources: USAF breach','why':'Cloud breach.','source':'Reuters','source_full':'Reuters','field':'Cybersecurity'},
  {'source_id':26,'head':'Philippine VP won’t quit','why':'Verdict due.','source':'Reuters','source_full':'Reuters','field':'Politics'},
  {'source_id':32,'head':'Niger: 13 troops die','why':'Thu. attack.','source':'Reuters','source_full':'Reuters / ministry','field':'Conflict'},
  {'source_id':36,'head':'Cairo crash: arrest','why':'Earlier crash.','source':'AA','source_full':'allAfrica','field':'Justice'},
  {'source_id':17,'head':'Hunger risk','why':'16 hotspots.','source':'UN','source_full':'UN News / FAO-WFP','field':'Food security'},
  {'source_id':20,'head':'Spain campaign ends','why':'Sunday vote.','source':'Reuters','source_full':'Reuters','field':'Elections'},
  {'source_id':21,'head':'Taiwan rallies end','why':'Saturday vote.','source':'Reuters','source_full':'Reuters','field':'Elections'},
  {'source_id':22,'head':'Poland AI deal','why':'$300m.','source':'Reuters','source_full':'Reuters','field':'Defence technology'},
  {'source_id':27,'head':'Nigeria: 17 killed','why':'Wed. attack.','source':'Reuters','source_full':'Reuters / police','field':'Conflict'},
  {'source_id':28,'head':'Shelters shut','why':'UN aid cuts.','source':'UNHCR','source_full':'Reuters / UNHCR','field':'Humanitarian aid'},
  {'source_id':29,'head':'Dutch seize 26 rare turtles','why':'Last week.','source':'NVWA','source_full':'Reuters / NVWA','field':'Conservation'},
  {'source_id':35,'head':'Zimbabwe cargo plan','why':'$1.3bn hub.','source':'AA','source_full':'allAfrica','field':'Infrastructure'},
  {'source_id':31,'head':'Thai mine probe','why':'River toxins.','source':'Reuters','source_full':'Reuters','field':'Environment'},
  {'source_id':33,'head':'SA health-law case win','why':'Process only.','source':'eNCA','source_full':'eNCA','field':'Public health'}
]

def coverage(source_id):
    country=COUNTRIES[source_id]
    return {'country':country,'band':COUNTRY_BANDS[country],
             'reason':GLOBAL_REASONS.get(source_id,'Country-based coverage; this edition prints Sudan in SUBSAHARA and Egypt in N AFRICA.')}

def evidence_tag(story):
    records=CONFIRMED.get(story['source_id'],[])
    publishers={r['publisher'] for r in records if r['date']=='2026-11-27' and r['url'].startswith('https://')}
    return 'CONFIRMED' if len(publishers)>=2 and story['tag']!='CLAIM' else story['tag']
