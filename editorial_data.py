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
  {'source_id':12,'head':'Serb students back Saicic','why':'Presidential bid.','source':'Al Jazeera / N1','source_full':'Al Jazeera / N1','field':'Elections'},
  {'source_id':13,'head':'AI shopping warning','why':'Verify AI agents.','source':'ACCC','source_full':'ACCC','field':'Consumer affairs'},
  {'source_id':14,'head':'Taiwan GDP forecast','why':'2026: +13.28%; AI demand.','source':'Reuters','source_full':'Reuters','field':'Economy'},
  {'source_id':15,'head':'Germany OKs €556bn','why':'2027 budget.','source':'DW','source_full':'DW','field':'Fiscal policy'},
  {'source_id':16,'head':'OPEC+ hold','why':'Q1 outlook.','source':'Reuters','source_full':'Reuters','field':'Energy'},
  {'source_id':18,'head':'UN urges Costa Rica','why':'Admit Albanese.','source':'UN','source_full':'UN News','field':'Human rights'},
  {'source_id':19,'head':'Sources: USAF breach','why':'Cloud breach.','source':'Reuters','source_full':'Reuters','field':'Cybersecurity'},
  {'source_id':26,'head':'Philippine VP won’t quit','why':'Verdict due.','source':'Reuters','source_full':'Reuters','field':'Politics'},
  {'source_id':32,'head':'Niger: 13 troops die','why':'Attack toll.','source':'Reuters','source_full':'Reuters / ministry','field':'Conflict'},
  {'source_id':36,'head':'Cairo crash: arrest','why':'Earlier crash.','source':'AA','source_full':'allAfrica','field':'Justice'},
  {'source_id':17,'head':'Hunger risk','why':'16 hotspots.','source':'UN','source_full':'UN News / FAO-WFP','field':'Food security'},
  {'source_id':20,'head':'Spain campaign ends','why':'Campaign closes.','source':'Reuters','source_full':'Reuters','field':'Elections'},
  {'source_id':21,'head':'Taiwan rallies end','why':'Final rallies.','source':'Reuters','source_full':'Reuters','field':'Elections'},
  {'source_id':22,'head':'Poland AI deal','why':'$300m.','source':'Reuters','source_full':'Reuters','field':'Defence technology'},
  {'source_id':27,'head':'Nigeria: 17 killed','why':'Police toll.','source':'Reuters','source_full':'Reuters / police','field':'Conflict'},
  {'source_id':28,'head':'Shelters shut','why':'Funding cuts.','source':'UNHCR','source_full':'Reuters / UNHCR','field':'Humanitarian aid'},
  {'source_id':29,'head':'Dutch seize 26 rare turtles','why':'Last week.','source':'NVWA','source_full':'Reuters / NVWA','field':'Conservation'},
  {'source_id':35,'head':'Zimbabwe cargo plan','why':'$1.3bn hub.','source':'AA','source_full':'allAfrica','field':'Infrastructure'},
  {'source_id':31,'head':'Thai mine probe','why':'River toxins.','source':'Reuters','source_full':'Reuters','field':'Environment'},
  {'source_id':33,'head':'SA health-law case win','why':'Process only.','source':'eNCA','source_full':'eNCA','field':'Public health'}
]

def coverage(source_id):
    country=COUNTRIES[source_id]
    return {'country':country,'band':COUNTRY_BANDS[country],
             'reason':GLOBAL_REASONS.get(source_id,'Country-based coverage; this edition prints Sudan in SUBSAHARA and Egypt in N AFRICA.')}

EVIDENCE_ORDER=('FORECAST','CLAIM','OFFICIAL','CONFIRMED','OFFICIALS','REPORTED')
EVIDENCE_DEFINITIONS={
  'CONFIRMED':'Two or more independent outlets corroborate the fact; repeated claims remain CLAIM.',
  'OFFICIAL':'Account supported by an inspected primary record; independent corroboration is not implied.'
}
UTC_CLOCK_EVENTS=[
  {'source_id':9,'clock':'02:21','label':'Seoul report','kind':'publication',
   'timestamp':'2026-11-27T11:21:40+09:00','precision':'minute','checked':True,
   'url':'https://en.yna.co.kr/view/AEN20261127003600315'},
  {'source_id':3,'clock':'15:30','label':'JPost posted','kind':'publication',
   'timestamp':'2026-11-27T15:30:44+00:00','precision':'minute','checked':True,
   'url':'https://www.jpost.com/middle-east/iran-news/article-916328'},
  {'source_id':2,'clock':'18:00','label':'NYSE close','kind':'market-close',
   'timestamp':'2026-11-27T13:00:00-05:00','precision':'minute','checked':True,
   'url':'https://www.nyse.com/markets/hours-calendars'},
  {'source_id':1,'clock':None,'label':'NZ count','kind':'date-only',
   'timestamp':None,'precision':'date-only','checked':False,
   'url':'https://elections.nz/media-and-news/2026/2026-general-election-official-results'}
]
# These are propositions assessed from the retained source checks, not labels
# inferred from how many publisher names happen to occur in an attribution.
EVIDENCE_FACTS={
  1:{'reason':'NZ official URL could not be inspected; do not certify its primary record.'},
  2:{'independent':True,'reason':'Reuters and AP separately report the market close.'},
  3:{'claim':True,'reason':'IRGC tanker/mine allegation remains independently unverified.'},
  4:{'reason':'Single Reuters account; no inspected primary closing record.'},
  5:{'claim':True,'reason':'Rights-group allegation of RSF attacks and toll; no independent confirmation.'},
  6:{'independent':True,'reason':'AP and BBC independently cover the attributed interview response.'},
  7:{'reason':'Reported statistical result, not a named-person quotation or an inspected release.'},
  8:{'reason':'Single NDTV account of the market close.'},
  9:{'statement':True,'reason':'Yonhap attributes the return announcement to the South Korean ministry.'},
  10:{'primary':True,'reason':'Inspected AFL match report supports the result.'},
  11:{'primary':True,'reason':'Inspected Formula 1 practice report supports FP1, not a race result.'},
  12:{'independent':True,'reason':'AP, DW and N1 support the student nomination independently.'},
  13:{'primary':True,'statement':True,'reason':'Inspected ACCC release supports the warning; primary precedes statement.'},
  14:{'future':True,'reason':'Annual GDP expectation is a forecast, not a final outcome.'},
   15:{'primary':True,'reason':'DW inspected the Bundestag approval record; no independent second outlet is counted in print.'},
  16:{'future':True,'reason':'OPEC+ output decision/outlook is prospective.'},
  17:{'future':True,'primary':True,'reason':'FAO-WFP outlook concerns worsening hunger over the coming six months.'},
  18:{'primary':True,'statement':True,'reason':'UN News primary account of Friday appeal examined in cycle16.'},
  19:{'claim':True,'reason':'Anonymous-source intrusion allegation; identity, extent and theft unconfirmed.'},
  20:{'reason':'Reuters report on campaign closing, not the future vote result.'},
  21:{'reason':'Reuters report on final rallies, not the future vote result.'},
  22:{'statement':True,'reason':'Reuters attributes the contract announcement to the defence minister.'},
  26:{'statement':True,'reason':'Sara Duterte is the named source of her refusal to resign.'},
  27:{'statement':True,'reason':'Friday police account of a Wednesday attack; the attributed report is selected.'},
   28:{'statement':True,'reason':'UNHCR is the named source of its shelter-closure statement.'},
   29:{'reason':'Reuters reports the NVWA disclosure; the agency attribution is not counted as a second outlet.'},
   31:{'reason':'Single Reuters account of a probe, not a verified finding of responsibility.'},
  32:{'statement':True,'reason':'Friday ministry account of Thursday attack; no inspected primary statement.'},
  33:{'reason':'eNCA reports rejection of process challenges; other constitutional cases remain.'},
  35:{'future':True,'reason':'Proposed cargo hub is planned, not built or guaranteed.'},
  36:{'reason':'Secondary account of an arrest over an earlier crash, not a finding of guilt.'}
}
# Only the publishers visibly credited in this edition are counted. A named
# witness/agency quoted by a newsroom is not a second outlet. Primary-only
# publishers are counted as sources and labelled as such in the reading key.
PUBLISHERS={
  1:['NZ Electoral Commission'],2:['Reuters','AP'],3:['Reuters','JPost'],
  4:['Reuters'],5:['Anadolu'],6:['AP','BBC'],7:['Reuters'],8:['NDTV'],9:['Yonhap'],
  10:['AFL'],11:['Formula 1'],12:['Al Jazeera','N1'],13:['ACCC'],14:['Reuters'],
   15:['DW'],16:['Reuters'],17:['UN News'],18:['UN News'],19:['Reuters'],
  20:['Reuters'],21:['Reuters'],22:['Reuters'],26:['Reuters'],27:['Reuters'],
  28:['Reuters'],29:['Reuters'],31:['Reuters'],32:['Reuters'],33:['eNCA'],35:['allAfrica'],36:['allAfrica']
}
PRIMARY_PUBLISHERS={1,10,11,13,17,18}

def classify_evidence(facts):
    tests={'FORECAST':facts.get('future',False),'CLAIM':facts.get('claim',False),
           'OFFICIAL':facts.get('primary',False),'CONFIRMED':facts.get('independent',False),
           'OFFICIALS':facts.get('statement',False),'REPORTED':True}
    return next(tag for tag in EVIDENCE_ORDER if tests[tag])

def evidence_tag(story,ordered=False):
    if ordered:return classify_evidence(EVIDENCE_FACTS[story['source_id']])
    records=CONFIRMED.get(story['source_id'],[])
    publishers={r['publisher'] for r in records if r['date']=='2026-11-27' and r['url'].startswith('https://')}
    return 'CONFIRMED' if len(publishers)>=2 and story['tag']!='CLAIM' else story['tag']
