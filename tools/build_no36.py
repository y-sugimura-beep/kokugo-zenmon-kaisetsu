"""Render this lesson with the committed No.35 HTML's unchanged CSS/JS.
Fallback for an unavailable cloud-only tategaki_html_build.py.
Usage: python3 build_preserved.py input.md output.html template.html
"""
from pathlib import Path
import re,html,sys
src,out,template=map(Path,sys.argv[1:4]); lines=src.read_text().splitlines(); base=template.read_text()
# Reuse readings already present in the template; add this lesson's difficult words.
ruby=dict(re.findall(r'<ruby>([^<]+)<rt>([^<]+)</rt></ruby>',base))
ruby.update({'神経細胞':'しんけいさいぼう','脳細胞':'のうさいぼう','大脳':'だいのう','中枢神経系':'ちゅうすうしんけいけい','協調':'きょうちょう','創造':'そうぞう','膨大':'ぼうだい','相互':'そうご','双方向':'そうほうこう','傍線':'ぼうせん','効率的':'こうりつてき','発想':'はっそう','衛星中継':'えいせいちゅうけい','民主的':'みんしゅてき'})
rr=re.compile('|'.join(map(re.escape,sorted(ruby,key=len,reverse=True))))
def inline(s,reading=True):
 parts=html.escape(s,quote=False).split('**'); result=[]
 for i,p in enumerate(parts):
  if reading and i%2==0:p=rr.sub(lambda m:f'<ruby>{m[0]}<rt>{ruby[m[0]]}</rt></ruby>',p)
  p=re.sub(r'\d{1,2}',lambda m:f'<span class="tcy">{m[0]}</span>',p)
  result.append(f'<strong>{p}</strong>' if i%2 else p)
 return ''.join(result)
sections=[]; title=lines[0][2:]; current={'kind':'intro','lines':[]}; sections.append(current)
for line in lines[1:]:
 if line.startswith('## '):
  h=line[3:];m=re.match(r'問(\d+)(?:（(\d+)）)?\s*(.*)',h);num,sub,heading=m.groups()
  current={'kind':'q','id':'q'+num+('-'+sub if sub else ''),'label':'問'+num+('('+sub+')' if sub else ''),'heading':heading,'lines':[]};sections.append(current)
 elif line=='---':current={'kind':'outro','lines':[]};sections.append(current)
 else:current['lines'].append(line)
answer_count=0
circ='①②③④⑤⑥⑦⑧⑨⑩'
def blocks(lines,outro=False):
 global answer_count
 result=[];i=0
 while i<len(lines):
  s=lines[i]
  if not s.strip():i+=1;continue
  if s.startswith('### '):result.append('<h3><span class="h3e">💡</span>'+inline(s[4:])+'</h3>');i+=1;continue
  if s.startswith('**答え：') and s.endswith('**'):
   answer_count+=1;n=answer_count
   result.append(f'<div class="answer"><div class="ans-tag">答え</div><div class="ans-wrap"><input type="checkbox" class="tg" id="ans{n}"><div class="ans-body">'+inline(s[5:-2],False)+f'</div><label class="reveal" for="ans{n}">👆 タップして答えを見る</label></div></div>');i+=1;continue
  if s.startswith('> '):
   q=[]
   while i<len(lines) and lines[i].startswith('> '):q.append(lines[i][2:]);i+=1
   if outro:result.append('<ul class="timeline">'+''.join('<li><span class="feel">💭</span>'+inline(x,False)+'</li>' for x in q)+'</ul>')
   else:result.append('<blockquote>'+''.join('<p>'+inline(x,False)+'</p>' for x in q)+'</blockquote>')
   continue
  if re.match(r'\d+\. ',s):
   items=[]
   while i<len(lines) and re.match(r'\d+\. ',lines[i]):items.append(re.sub(r'^\d+\. ','',lines[i]));i+=1
   result.append('<ol class="num">'+''.join(f'<li><span class="n">{circ[j]}</span>'+inline(x)+'</li>' for j,x in enumerate(items))+'</ol>');continue
  if s.startswith('- '):
   items=[]
   while i<len(lines) and (lines[i].startswith('- ') or lines[i].startswith('  ')):
    if lines[i].startswith('- '):items.append([lines[i][2:]])
    else:items[-1].append(lines[i].strip())
    i+=1
   is_choice=all(re.match(r'^\*\*[アイウエオカキク]\*\*',x[0]) for x in items)
   lis=[]
   for x in items:
    m=re.match(r'^\*\*([アイウエオカキク])\*\*\s*(.*)',x[0])
    if is_choice:
     lis.append('<li><div class="opt-head"><span class="kana">'+m[1]+'</span><span class="opt">'+inline(m[2])+'</span></div><div class="opt-body">'+inline(' '.join(x[1:]))+'</div></li>')
    else:lis.append('<li>'+inline(' '.join(x))+'</li>')
   result.append('<ul class="'+('choices' if is_choice else 'plain')+'">'+''.join(lis)+'</ul>');continue
  p=[s];i+=1
  while i<len(lines) and lines[i].strip() and not re.match(r'^(### |\*\*答え：|> |\d+\. |- )',lines[i]):p.append(lines[i]);i+=1
  result.append('<p>'+inline(' '.join(p))+'</p>')
 return ''.join(result)
main_title,subtitle=title.split('――',1);main_title=re.sub(r'^No\.\d+','',main_title)
body=[];nav=[];qindex=0
for sec in sections:
 kind=sec['kind']
 if kind=='intro':body.append('<section class="card intro"><div class="mascot">🧒💭</div><h2 class="intro-h">'+inline(subtitle)+'</h2>'+blocks(sec['lines'])+'</section>')
 elif kind=='outro':body.append('<section class="card outro" id="outro"><h2 class="intro-h">🧭 五問をならべてみると</h2>'+blocks(sec['lines'],True)+'<div class="ending">🎊 おつかれさま！　ここまで読めたらバッチリやで 🎊</div></section>')
 else:
  c=qindex%6+1;qindex+=1
  nav.append(f'<a class="chip" href="#{sec["id"]}" style="--c:var(--c{c})">{sec["label"]}</a>')
  body.append(f'<section class="card q" id="{sec["id"]}" style="--c:var(--c{c});--cl:var(--cl{c});--cd:var(--cd{c})"><h2><span class="qnum"><span class="qe">🔍</span>'+inline(sec['label'])+'</span><span class="qtitle">'+inline(sec['heading'])+'</span></h2>'+blocks(sec['lines'])+'</section>')
page=re.sub(r'<title>.*?</title>','<title>'+html.escape(main_title+'｜'+subtitle)+'</title>',base,flags=re.S)
page=re.sub(r'<div class="ttl">.*?</div>','<div class="ttl"><span class="badge">国語 No.36</span>'+html.escape(main_title)+'</div>',page,count=1,flags=re.S)
page=re.sub(r'<nav class="chips">.*?</nav>','<nav class="chips">'+''.join(nav)+'</nav>',page,count=1,flags=re.S)
page=re.sub(r'(<main class="book" id="book">).*?(</main>)',lambda m:m[1]+'\n'+''.join(body)+'\n'+m[2],page,count=1,flags=re.S)
out.write_text(page)
print('Rendered',qindex,'question cards,',answer_count,'answer fields;',len(page.encode()),'bytes')
