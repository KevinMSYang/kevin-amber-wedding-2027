import openpyxl,json,sys,re,hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
w=openpyxl.load_workbook(sys.argv[1],data_only=True)
def rows(sheet,header,fields):
 out=[]; active=False
 for r in w[sheet].values:
  if tuple(r[:len(header)])==tuple(header): active=True; continue
  if active:
   if not r[0] or not r[1]: break
   out.append({k:r[i] for k,i in fields.items()})
 return out
s=rows('Schedule',['Date','Category','Task'],{'date':0,'category':1,'task':2,'due':4,'status':5}) if False else [{'date':r[0],'category':r[1],'task':r[2],'due':r[4],'status':r[5]} for r in list(w['Schedule'].values)[4:] if r[1] and r[2] and r[5] and r[2] not in ['確認新人護照姓名及修正 Invoice p2','確認正式收款公司名稱及付款方式']]
b=rows('Budget',['Category','Item','Amount'],{'category':0,'item':1,'amount':2,'currency':3,'status':4,'paid':6,'remaining':7,'paymentStatus':9})
p=rows('Budget',['Paid Date','Budget Item','Payment'],{'date':0,'item':2,'amount':3,'currency':4,'payer':5,'actual':6})
u=rows('Budget',['Due Date','Item','Amount'],{'date':0,'item':1,'amount':2,'currency':3})
a=rows('Accommodation',['Hotel','Room Type'],{'hotel':0,'room':1,'included':2,'rate':3,'net':4,'currency':5})
q=rows('Agreement Review',['Vendor','Question','Status'],{'vendor':0,'question':1,'status':2})
q=[x for x in q if x['status'] in ['Open','Waiting','Resolved','Risk Accepted']]
for x in q:x['id']=hashlib.sha256((x['vendor']+x['question']).encode()).hexdigest()[:16]
g=rows('Guest List',['Event','Side','Name'],{'event':0,'side':1,'estimated':3,'confirmed':4,'status':5})
groups=[]
for e,side in sorted(set((x['event'],x['side']) for x in g)):
 z=[x for x in g if x['event']==e and x['side']==side];groups.append(dict(event=e,side=side,entries=len(z),confirmed=sum(x['confirmed'] or 0 for x in z) if any(x['confirmed'] is not None for x in z) else None,pending=sum(x['status']=='Pending' for x in z)))
k=rows('Wedding Package',['Category','Item','Included'],{'category':0,'item':1,'included':2,'price':4,'currency':5,'status':6})
r=rows('Agreement Review',['Vendor','Item','Finding'],{'vendor':0,'item':1,'status':5});r=[x for x in r if x['item'] not in ['Name spelling','Bank beneficiary','Credit card documents']]
f=rows('Photo Shoot',['Project','Task','Owner'],{'project':0,'task':1,'due':3,'status':4});f=[x for x in f if x['task']!='Reference folder']
flow=next(r[7] for r in w['Schedule'].values if r[2]=='確認婚禮當日時間流程')
times=re.findall(r'\d{2}:\d{2}–\d{2}:\d{2}',flow)
assert len(times)==3
arrival=next(x['date'] for x in s if x['task']=='入住')
departure=next(x['date'] for x in s if x['task']=='退房')
shared={'events':[{'name':'Taiwan Family Banquet','date':next(x['date'] for x in s if x['task']=='台灣家宴午宴'),'venue':'大院子玻璃屋餐廳','time':'午宴・待正式簽約'},{'name':'Bali Wedding','date':next(x['date'] for x in s if x['task']=='TRESNA 婚禮'),'venue':'AYANA · TRESNA Chapel','time':times[0].split('–')[0]}],'hotels':a,'itinerary':[{'time':t,'activity':n} for t,n in zip(times,['Wedding Ceremony','Cocktail Reception','Wedding Dinner'])]}
assert a and len({x['id'] for x in q})==len(q)
assert sum(x['actual'] for x in p)==sum(x['paid'] or 0 for x in b)
planning={'Schedule':s,'Budget':b,'Payments':p,'Upcoming Payments':u,'Accommodation':a,'Guest List':groups,'Wedding Package':k,'Agreement Review':r,'Photo Shoot':f,'Questions':q,'totalPaid':sum(x['actual'] for x in p)}
for name,data in [('shared',shared),('planning',planning),('version',{'version':'V4','date':datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat()}),('guest',{'arrival':arrival,'departure':departure,'travel':'航班、接送、服裝及入境規定待更新'})]:
 (root/'data'/f'{name}.json').write_text(json.dumps(data,ensure_ascii=False,default=str),encoding='utf8')
print('PASS: source extraction and paid reconciliation')
