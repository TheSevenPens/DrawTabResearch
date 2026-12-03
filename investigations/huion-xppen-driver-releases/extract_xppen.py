"""Collect dated XPPen download-list observations. Uses Python 3 and curl.
Writes JSON to stdout and coverage diagnostics to stderr. No installers fetched.
"""
from concurrent.futures import ThreadPoolExecutor
import subprocess, re, json, html, datetime, collections, sys
def curl(url):
 return subprocess.run(["curl","-sSL","--retry","1","--max-time","20",url],capture_output=True,text=True).stdout
index="https://www.xp-pen.com/download"
h=curl(index)
pages=dict((u,html.unescape(re.sub(r"<[^>]+>","",n)).strip()) for u,n in re.findall(r'<a href="(https://www\.xp-pen\.com/download/[^"]+)" class="download_menu_a[^"]*">([\s\S]*?)</a>',h))
def parse(q):
 u,n=q
 h=curl(u)
 if 'id="driverDownloadList"' not in h: return u,n,[],0
 h=h.split('id="driverDownloadList"',1)[-1]
 out=[]
 modes=list(re.finditer(r'<div class="driver_item [^"]*" data-tab-group="(mac|windows|linux|android)">',h))
 for i,m in enumerate(modes):
  g=h[m.end():modes[i+1].start() if i+1<len(modes) else len(h)]
  g=re.split(r'<div class="driver_(?:manual_list|download_wrap)|data-tab-group="(?:other|manuals)',g)[0]
  for s in re.split(r'<div class="driver_history_item">',g):
   title=re.search(r'class="driver_item_(?:title|name)"[^>]*>(.*?)</(?:h3|p)>',s,re.S)
   t=re.search(r'class="driver_item_time"[^>]*>\s*([A-Za-z]{3} \d{1,2},\d{4})',s)
   a=re.search(r'<a data-id="(\d+)" data-pid="(\d+)" data-ext="([^"]+)"',s)
   p=re.search(r'class="driver_item_name system"[^>]*>(.*?)</div>',s,re.S)
   if title and t and a:
    ver=html.unescape(re.sub(r'<[^>]+>',' ',title.group(1)))
    ver=' '.join(ver.split())
    os=m.group(1)
    date=datetime.datetime.strptime(t.group(1),"%b %d,%Y").date().isoformat()
    d="https://www.xp-pen.com/download/file.html?id=%s&pid=%s&ext=%s"%a.groups()
    out.append([os,ver,date,d,' '.join(html.unescape(p.group(1)).split()) if p else ''])
 return u,n,out,h.count('js-update-log-open')
with ThreadPoolExecutor(max_workers=10) as pool:
 result=list(pool.map(parse,pages.items()))
agg={}
for u,n,rows,logs in result:
 for o,v,t,d,p in rows:
  k=(o,v,t,d.split('id=')[1].split('&')[0])
  if k not in agg or len(agg[k][7])<len(p):
   agg[k]=[o,v,t,d,u,n,logs,p]
print('pages',len(pages),'processed',sum(bool(x[2]) for x in result),'rows',sum(len(x[2]) for x in result),'unique artifacts',len(agg),'logs',[(x[1],x[3]) for x in result if x[3]], file=sys.stderr)
print('empty',[(x[0],x[1]) for x in result if not x[2]], file=sys.stderr)
print(json.dumps(list(agg.values()), ensure_ascii=False, indent=2))

