"""
国語解説Markdown → 縦書き・単一ファイルHTML 変換スクリプト
使い方:  python3 -I tategaki_html_build.py 入力.md 出力.html [バッジ文字]
  バッジ文字を省略すると、入力ファイル名の No30 などから「国語 No.30」を作る。
対応するMarkdownの形は「国語解説_縦書きHTML化ルール.md」を参照。
"""
import re, sys, html, os

src_path, out_path = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3:
    badge = sys.argv[3]
else:
    m = re.search(r"No\.?(\d+)", os.path.basename(src_path))
    badge = f"国語 No.{m.group(1)}" if m else "国語"
lines = open(src_path, encoding="utf-8").read().split("\n")

# ---------- ふりがな ----------
RUBY = {
    "全身全霊":"ぜんしんぜんれい","臆病":"おくびょう","捨て鉢":"すてばち","没入":"ぼつにゅう",
    "奈落":"ならく","傍線":"ぼうせん","平常":"へいじょう","推測":"すいそく","達成感":"たっせいかん",
    "絶望":"ぜつぼう","反抗心":"はんこうしん","課外":"かがい","順不同":"じゅんふどう","指示語":"しじご",
    "難問":"なんもん","担任":"たんにん","状況":"じょうきょう","表情":"ひょうじょう","態度":"たいど",
    "意志":"いし","板ばさみ":"いたばさみ","出来事":"できごと","仲間はずれ":"なかまはずれ",
    "随筆":"ずいひつ","筆者":"ひっしゃ","価値観":"かちかん","好奇心":"こうきしん","一斉":"いっせい",
    "自発":"じはつ","積極":"せっきょく","別解":"べっかい","具体的":"ぐたいてき","実体験":"じったいけん",
    "句点":"くてん","空欄":"くうらん","根拠":"こんきょ","答案":"とうあん","記号":"きごう","興味":"きょうみ",
    "経験":"けいけん","実際":"じっさい","設問":"せつもん","選択肢":"せんたくし","条件":"じょうけん",
    "添加物":"てんかぶつ","辞典":"じてん","辞表":"じひょう","利潤":"りじゅん","法律":"ほうりつ","心底":"しんそこ",
    "疑問":"ぎもん","食卓":"しょくたく","開発":"かいはつ","用途":"ようと","企業":"きぎょう","利益":"りえき",
    "消費者":"しょうひしゃ","環境":"かんきょう","提供":"ていきょう","増量":"ぞうりょう","役割":"やくわり",
    "適正":"てきせい","違法":"いほう","規定":"きてい","安価":"あんか","利点":"りてん","相談":"そうだん",
    "解決":"かいけつ","明確":"めいかく","括弧":"かっこ","日持ち":"ひもち","作業性":"さぎょうせい",
    "酸化防止剤":"さんかぼうしざい","保存料":"ほぞんりょう","着色料":"ちゃくしょくりょう","結着剤":"けっちゃくざい",
    "乳化剤":"にゅうかざい","化学調味料":"かがくちょうみりょう","組織状大豆":"そしきじょうだいず","製品":"せいひん",
    "現実":"げんじつ","直接":"ちょくせつ","価格":"かかく","翌日":"よくじつ","提出":"ていしゅつ","本来":"ほんらい","優れ":"すぐれ",
    "不測":"ふそく","捕食者":"ほしょくしゃ","稚魚":"ちぎょ","濃縮":"のうしゅく","蒸発":"じょうはつ","淡水":"たんすい",
    "密室":"みっしつ","居間":"いま","嗜虐的":"しぎゃくてき","耽る":"ふける","容赦":"ようしゃ",
    "能動":"のうどう","受動":"じゅどう","回避":"かいひ","受信装置":"じゅしんそうち",
    "旧石器時代":"きゅうせっきじだい","原始社会":"げんししゃかい","古墳時代":"こふんじだい",
    "骨格":"こっかく","栄養失調":"えいようしっちょう","湿気":"しっけ","静電気":"せいでんき",
    "灸":"きゅう","鍼":"はり","漢方薬":"かんぽうやく","白血球":"はっけっきゅう",
    "東洋医学":"とうよういがく","丹波康頼":"たんばのやすより","医心方":"いしんぽう","翻訳":"ほんやく",
    "毛織物":"けおりもの","綿織物":"めんおりもの","植民地":"しょくみんち","奴隷":"どれい",
    "儀礼":"ぎれい","綿花":"めんか","獲得":"かくとく","排除":"はいじょ",
    "染料":"せんりょう","香料":"こうりょう","調味料":"ちょうみりょう","水準":"すいじゅん",
}
RUBY.update({'狼狽': 'ろうばい', '咳払い': 'せきばらい', '安堵感': 'あんどかん', '差別': 'さべつ', '迫害': 'はくがい', '中傷': 'ちゅうしょう', '襖': 'ふすま', '懇願': 'こんがん', '無力感': 'むりょくかん', '寄せ書き': 'よせがき', '仮眠': 'かみん', '霞': 'かす', '療養': 'りょうよう', '容態': 'ようだい', '頻度': 'ひんど', '恨め': 'うらめ', '憤り': 'いきどおり', '隔たり': 'へだたり', '苦悩': 'くのう', '気遣': 'きづか', '誤解': 'ごかい', '漠然': 'ばくぜん', '懸命': 'けんめい', '膨大': 'ぼうだい', '神経細胞': 'しんけいさいぼう', '頬': 'ほお', '膝': 'ひざ', '拳': 'こぶし', '拭い': 'ぬぐい', '原理': 'げんり', '飛躍': 'ひやく', '余裕': 'よゆう', '拒絶': 'きょぜつ', '表す': 'あらわす', '肯定': 'こうてい'})
RUBY.update({
    "幹線道路":"かんせんどうろ","山荘":"さんそう","小樽":"おたる","雪景":"せっけい",
    "挨拶":"あいさつ","譲":"ゆず","脇":"わき","礼儀":"れいぎ","叩":"たた",
    "疎開":"そかい","朗読劇":"ろうどくげき","遺品":"いひん","克明":"こくめい",
    "他愛":"たあい","雀":"すずめ","最期":"さいご","悲惨":"ひさん","水永龍男":"みずながたつお",
    "風潮":"ふうちょう","畏敬":"いけい","臓器":"ぞうき","腎臓":"じんぞう","相撲":"すもう",
})
ruby_re = re.compile("|".join(sorted(map(re.escape, RUBY), key=len, reverse=True)))
def add_ruby(s):
    return ruby_re.sub(lambda m: f"<ruby>{m.group(0)}<rt>{RUBY[m.group(0)]}</rt></ruby>", s)

def tcy(s):
    return re.sub(r"(\d{1,2})", r'<span class="tcy">\1</span>', s)

def inline(s, ruby=True):
    """escape → bold → ruby(非bold部のみ) → 縦中横"""
    parts = html.escape(s, quote=False).replace("`", "").split("**")
    out = []
    for i, p in enumerate(parts):
        p = tcy(p)
        if i % 2 == 1:
            out.append(f"<strong>{p}</strong>")
        else:
            out.append(add_ruby(p) if ruby else p)
    return "".join(out)

# ---------- ブロック解析 ----------
title = ""
sections = []   # dict(kind, num, heading, blocks)
cur = None
def new_section(kind, heading="", num="", sub=""):
    global cur
    cur = {"kind": kind, "heading": heading, "num": num, "sub": sub, "blocks": []}
    sections.append(cur)

i = 0
para = []
def flush_para():
    global para
    if para:
        text = " ".join(para).strip()
        if text:
            cur["blocks"].append(("p", text))
        para = []

while i < len(lines):
    ln = lines[i]
    if ln.startswith("# "):
        title = ln[2:].strip(); i += 1; continue
    if ln.startswith("## "):
        flush_para()
        h = ln[3:].strip()
        m = re.match(r"問(\d+)\s*(?:[（(](\d+)[）)])?\s*(.*)", h)
        new_section("q", m.group(3), m.group(1), m.group(2) or "") if m else new_section("q", h)
        i += 1; continue
    if cur is None:
        new_section("intro")
    if ln.startswith("### "):
        flush_para(); cur["blocks"].append(("h3", ln[4:].strip())); i += 1; continue
    if ln.strip() == "---":
        flush_para(); new_section("outro"); i += 1; continue
    if ln.startswith(">"):
        flush_para()
        qlines = []
        while i < len(lines) and lines[i].startswith(">"):
            qlines.append(lines[i][1:].lstrip(" ")); i += 1
        # 空行で段落、行末2スペースで改行
        paras, buf = [], []
        for q in qlines:
            if q.strip() == "":
                if buf: paras.append(buf); buf = []
            else:
                buf.append(q)
        if buf: paras.append(buf)
        cur["blocks"].append(("quote", [[x.rstrip() for x in p] for p in paras]))
        continue
    if re.match(r"^\d+\. ", ln):
        flush_para()
        items = []
        while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
            items.append(re.sub(r"^\d+\. ", "", lines[i]).strip()); i += 1
        cur["blocks"].append(("olist", items))
        continue
    if ln.startswith("- "):
        flush_para()
        items = []
        while i < len(lines) and (lines[i].startswith("- ") or lines[i].startswith("  ")):
            if lines[i].startswith("- "):
                items.append([lines[i][2:]])
            elif lines[i].strip():
                items[-1].append(lines[i].strip())
            i += 1
        cur["blocks"].append(("list", items))
        continue
    if ln.strip() == "":
        flush_para(); i += 1; continue
    para.append(ln.strip()); i += 1
flush_para()

# ---------- レンダリング ----------
EMO = {"1":"🔍","2":"✏️","3":"🔥","4":"👉","5":"🕳️","6":"🎉"}
FEEL = [("不安","😟"),("反抗","😤"),("絶望","😱"),("達成","🤩")]
H3EMO = [("何を","🤔"),("どう答える","🤔"),("聞かれている","🤔"),("動作だけ","🤔"),
         ("どこ","📖"),("戻る","📖"),("直前","📖"),("探す","📖"),
         ("比べて","⚖️"),("順番まで","⚖️"),
         ("答えの形","✍️"),("最初の五文字","✍️"),("残る","✅"),
         ("入れ替え","🔁"),("足りる","💡"),("決められ","💡"),("いじけた","💡"),("奈落","💡")]
def h3_emoji(t):
    for k, e in H3EMO:
        if k in t: return e
    return "💡"

ANS=[0]
CIRC="①②③④⑤⑥⑦⑧⑨⑩"
def answer_box(body_html):
    ANS[0] += 1
    return (f'<div class="answer"><div class="ans-tag">答え</div>'
            f'<div class="ans-wrap"><input type="checkbox" class="tg" id="ans{ANS[0]}">'
            f'<div class="ans-body">{body_html}</div>'
            f'<label class="reveal" for="ans{ANS[0]}">👆 タップして答えを見る</label></div></div>')
def render_blocks(blocks):
    """空の **答え：** の直後に番号リストが来たら、まとめて答えボックスにする"""
    out, i = [], 0
    while i < len(blocks):
        b = blocks[i]
        if (b[0] == "p" and re.match(r"^\*\*答え：\s*\*\*$", b[1])
                and i + 1 < len(blocks) and blocks[i+1][0] in ("olist", "list")):
            items = blocks[i+1][1]
            items = [x if isinstance(x, str) else " ".join(x) for x in items]
            lis = "".join(f'<li><span class="n">{CIRC[k] if k < len(CIRC) else k+1}</span>'
                          f'{inline(x.replace("**",""), ruby=False)}</li>' for k, x in enumerate(items))
            out.append(answer_box(f'<ol class="num">{lis}</ol>'))
            i += 2; continue
        out.append(render_block(b)); i += 1
    return "".join(out)
def render_block(b, ruby=True):
    kind, data = b
    if kind == "p":
        m = re.match(r"^\*\*答え：(.*?)\*\*\s*(.*)$", data)
        if m:
            body = inline(m.group(1), ruby=False)
            if m.group(2).strip():
                body += f'<span class="note">{inline(m.group(2).strip(), ruby=False)}</span>'
            return answer_box(body)
        m = re.match(r"^\*\*([アイウエオカキク])\*\*(.*)$", data)
        if m:
            return (f'<ul class="choices"><li><div class="opt-head"><span class="kana">{m.group(1)}</span></div>'
                    f'<div class="opt-body">{inline(m.group(2).strip(), ruby=False)}</div></li></ul>')
        return f"<p>{inline(data, ruby)}</p>"
    if kind == "olist":
        lis = "".join(f'<li><span class="n">{CIRC[i] if i < len(CIRC) else i+1}</span>{inline(x)}</li>' for i, x in enumerate(data))
        return f'<ol class="num">{lis}</ol>'
    if kind == "h3":
        return f'<h3><span class="h3e">{h3_emoji(data)}</span>{inline(data)}</h3>'
    if kind == "quote":
        ps = []
        for p in data:
            ps.append("<p>" + "<br>".join(inline(x, ruby=False) for x in p) + "</p>")
        return '<blockquote>' + "".join(ps) + '</blockquote>'
    if kind == "list":
        lis = []
        is_choice = all(re.match(r"^\*\*[アイウエオカキク]\*\*", it[0]) for it in data)
        for it in data:
            if is_choice:
                m = re.match(r"^\*\*([アイウエオカキク])\*\*(.*)$", it[0])
                head = f'<span class="kana">{m.group(1)}</span><span class="opt">{inline(m.group(2).strip(), ruby=False)}</span>'
                body = "<br>".join(inline(x) for x in it[1:])
                lis.append(f'<li><div class="opt-head">{head}</div><div class="opt-body">{body}</div></li>')
            else:
                lis.append("<li>" + "<br>".join(inline(x) for x in it) + "</li>")
        cls = "choices" if is_choice else "plain"
        return f'<ul class="{cls}">' + "".join(lis) + "</ul>"
    return ""

def render_outro(sec):
    out = []
    for b in sec["blocks"]:
        if b[0] == "quote":
            items = []
            for p in b[1]:
                for line in p:
                    emo = next((e for k, e in FEEL if k in line), "💭")
                    items.append(f'<li><span class="feel">{emo}</span>{inline(line, ruby=False)}</li>')
            out.append('<ul class="timeline">' + "".join(items) + "</ul>")
        else:
            out.append(render_block(b))
    return "".join(out)

title = re.sub(r"^No\.?\d+\s*", "", title)  # バッジと重なるので先頭の No.30 は外す
main_title, sub_title = (title.split("――") + [""])[:2]
if not sub_title:
    sub_title = main_title

KAN = {1:"一",2:"二",3:"三",4:"四",5:"五",6:"六",7:"七",8:"八",9:"九",10:"十"}
qcount = len({x["num"] for x in sections if x["kind"] == "q"})
EMOS = ["🔍","✏️","🔥","👉","🕳️","🎉","⭐","🌈","🎯","🚀"]
def qid(sec):   return f'q{sec["num"]}' + (f'-{sec["sub"]}' if sec["sub"] else "")
def qlabel(sec): return f'問{sec["num"]}' + (f'({sec["sub"]})' if sec["sub"] else "")
qi = 0
body = []
for sec in sections:
    if sec["kind"] == "intro":
        body.append('<section class="card intro"><div class="mascot">🧒💭</div>'
                    f'<h2 class="intro-h">{inline(sub_title)}</h2>'
                    + render_blocks(sec["blocks"]) + "</section>")
    elif sec["kind"] == "q":
        n = sec["num"]; ci = qi % 6 + 1
        subhtml = f'<span class="tcy">({sec["sub"]})</span>' if sec["sub"] else ""
        body.append(f'<section class="card q" id="{qid(sec)}" style="--c:var(--c{ci});--cl:var(--cl{ci});--cd:var(--cd{ci})">'
                    f'<h2><span class="qnum"><span class="qe">{EMOS[qi % len(EMOS)]}</span>問<span class="tcy">{n}</span>{subhtml}</span>'
                    f'<span class="qtitle">{inline(sec["heading"])}</span></h2>'
                    + render_blocks(sec["blocks"]) + "</section>")
        qi += 1
    else:
        body.append('<section class="card outro" id="outro"><h2 class="intro-h">🧭 ' + KAN.get(qcount, str(qcount)) + '問をならべてみると</h2>' + render_outro(sec)
                    + '<div class="ending">🎊 おつかれさま！　ここまで読めたらバッチリやで 🎊</div></section>')

nav = "".join(f'<a class="chip" href="#{qid(x)}" style="--c:var(--c{k % 6 + 1})">{qlabel(x)}</a>'
              for k, x in enumerate([x for x in sections if x["kind"] == "q"]))

page = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(main_title)}｜{html.escape(sub_title)}</title>
<style>
:root{{
  --bg:#fff8e7; --ink:#3b3024; --sub:#7a6a55; --card:#ffffff;
  --c1:#ff7b54; --cl1:#ffe6dc; --cd1:#c94f2c;
  --c2:#ffb02e; --cl2:#fff1cf; --cd2:#b87400;
  --c3:#4cc37a; --cl3:#dff7e7; --cd3:#1f8a4c;
  --c4:#4aa8ff; --cl4:#dfefff; --cd4:#1f6fc4;
  --c5:#9b7bff; --cl5:#ebe4ff; --cd5:#6b4fd1;
  --c6:#ff6fa8; --cl6:#ffe1ee; --cd6:#c93d78;
  --ans:#fff6b3; --ansb:#f2b600;
}}
*{{box-sizing:border-box}}
html,body{{height:100%;margin:0}}
body{{
  display:flex;flex-direction:column;height:100dvh;overflow:hidden;
  background:var(--bg);
  background-image:radial-gradient(#ffd9a8 1.6px,transparent 1.7px),radial-gradient(#ffd9a8 1.6px,transparent 1.7px);
  background-size:28px 28px;background-position:0 0,14px 14px;
  color:var(--ink);
  font-family:"Hiragino Maru Gothic ProN","Hiragino Maru Gothic Pro","Hiragino Sans","BIZ UDPGothic","Yu Gothic","YuGothic","Meiryo","Noto Sans CJK JP",sans-serif;
  -webkit-text-size-adjust:100%;
}}
/* ===== 上のバー（横書き） ===== */
header.top{{
  flex:none;writing-mode:horizontal-tb;background:#fff;border-bottom:3px dashed #ffd27a;
  padding:calc(8px + env(safe-area-inset-top,0px)) 16px 8px;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;
}}
.ttl{{font-weight:800;font-size:clamp(15px,2.4vmin,20px);display:flex;align-items:center;gap:8px;white-space:nowrap}}
.ttl .badge{{background:#ff7b54;color:#fff;border-radius:999px;padding:2px 10px;font-size:.8em}}
nav.chips{{display:flex;gap:6px;flex-wrap:wrap;margin-left:auto}}
.chip{{white-space:nowrap;text-decoration:none;color:#fff;background:var(--c);border-radius:999px;padding:3px 11px;font-weight:700;font-size:13px;box-shadow:0 2px 0 rgba(0,0,0,.12)}}
.chip:active{{transform:translateY(2px);box-shadow:none}}
#allbtn{{font:inherit;font-weight:700;font-size:13px;border:2px solid #f2b600;background:var(--ans);color:#6b4f00;border-radius:999px;padding:4px 12px;cursor:pointer}}
.bar{{flex:none;height:6px;background:#ffe8c2}}
.bar i{{display:block;height:100%;width:0;background:linear-gradient(90deg,#ff7b54,#ffb02e,#4cc37a,#4aa8ff,#9b7bff,#ff6fa8);transition:width .15s}}
/* ===== 本文（縦書き） ===== */
main.book{{
  flex:1;min-height:0;writing-mode:vertical-rl;text-orientation:mixed;
  overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;
  padding:18px 22px 18px 22px;
  font-size:clamp(16px,2.3vmin,21px);line-height:2;letter-spacing:.05em;
  font-feature-settings:"palt" 0;
}}
.card{{
  background:var(--card);border:3px solid var(--c,#ffb02e);border-radius:22px;
  padding:26px 28px;margin-left:30px;box-shadow:0 6px 0 var(--cl,#ffe6c7),0 10px 24px rgba(120,80,20,.08);
}}
.card:last-child{{margin-left:4px}}
.intro{{--c:#ffb02e;--cl:#fff1cf}}
.outro{{--c:#4cc37a;--cl:#dff7e7}}
.mascot{{font-size:2.6em;line-height:1;text-orientation:upright;margin-left:.3em}}
h2{{margin:0 0 0 1.2em;font-size:1.25em;line-height:1.6}}
.intro-h{{color:#b87400;background:var(--cl);border-radius:999px;padding:.5em .35em;inline-size:fit-content}}
.q h2{{display:flex;flex-direction:row;align-items:center;gap:.7em;background:var(--c);color:#fff;border-radius:999px;padding:.6em .45em;margin-left:1.4em}}
.qnum{{background:#fff;color:var(--cd);border-radius:999px;padding:.35em .2em;font-weight:900;display:inline-flex;flex-direction:row;align-items:center;gap:.2em}}
.qe{{text-orientation:upright;font-size:1.3em;line-height:1}}
.qtitle{{font-weight:800;text-shadow:0 1px 0 rgba(0,0,0,.15)}}
h3{{font-size:1.05em;margin:.6em 0 .2em 1em;color:var(--cd,#b87400);background:var(--cl,#fff1cf);border-radius:999px;padding:.35em .3em;inline-size:fit-content;line-height:1.7;font-weight:800}}
.h3e{{text-orientation:upright;margin-bottom:.3em}}
p{{margin:0 0 0 .9em}}
strong{{color:var(--cd,#c94f2c);font-weight:900;background:linear-gradient(to right,transparent 55%,var(--cl,#ffe6dc) 55%)}}
.tcy{{text-combine-upright:all;-webkit-text-combine:horizontal}}
ruby{{ruby-align:center}} rt{{font-size:.5em;color:var(--sub);letter-spacing:0;opacity:.95}}
blockquote{{
  margin:.2em 0 .2em 1em;padding:.6em .7em;background:#f7f4ee;border-right:6px solid var(--c,#ffb02e);border-radius:14px;
  color:#4a3f33;font-weight:600;
}}
blockquote p{{margin-left:1em}} blockquote p:first-child{{margin-left:0}}
ul{{margin:.2em 0 .2em 1em;padding:0;list-style:none}}
ul.plain li{{margin-left:.6em;padding-right:1.1em;position:relative}}
ul.plain li::before{{content:"●";position:absolute;right:0;top:.05em;color:var(--c,#ffb02e);font-size:.7em}}
ul.choices li{{margin-left:.8em;background:#faf9f6;border-radius:16px;padding:.7em .6em;border:2px dashed #e5ddd0}}
.opt-head{{display:flex;flex-direction:row;align-items:center;gap:.5em}}
.kana{{display:inline-block;background:var(--c,#ffb02e);color:#fff;font-weight:900;border-radius:50%;width:1.7em;height:1.7em;line-height:1.7em;text-align:center;text-orientation:upright;letter-spacing:0;flex:none}}
.opt{{font-weight:700}}
.opt-body{{margin-left:.7em;color:#5a4d3e}}
/* 答え */
.answer{{margin:.4em 0 .4em 1.1em;display:flex;flex-direction:column;align-items:stretch}}
.ans-tag{{background:var(--ansb);color:#fff;font-weight:900;border-radius:999px;padding:.4em .2em;inline-size:fit-content;margin-left:.5em;text-align:center}}
.ans-wrap{{position:relative;background:var(--ans);border:3px solid var(--ansb);border-radius:18px;padding:.8em .7em;}}
.ans-body{{font-weight:900;font-size:1.08em;color:#5a3d00;transition:filter .35s;}}
.ans-body .note{{display:block;margin-left:.6em;font-size:.8em;font-weight:700;color:#8a6a1a}}
ol.num{{margin:0;padding:0;list-style:none}} ol.num li{{margin-left:.5em}} ol.num li:first-child{{margin-left:0}}
.ans-body ol.num li{{margin-left:.9em}} .ans-body ol.num li:first-child{{margin-left:0}}
ol.num .n{{text-orientation:upright;color:var(--cd,#b87400);font-weight:900;margin-bottom:.2em}}
.tg{{position:absolute;opacity:0;width:0;height:0;margin:0;pointer-events:none}}
.tg:not(:checked) ~ .ans-body{{filter:blur(7px);user-select:none}}
.tg:checked ~ .reveal{{display:none}}
.reveal{{position:absolute;inset:0;margin:auto;display:block;inline-size:fit-content;block-size:fit-content;font:inherit;font-weight:800;font-size:.9em;
  writing-mode:horizontal-tb;background:#fff;border:2px solid var(--ansb);border-radius:999px;padding:8px 14px;cursor:pointer;box-shadow:0 3px 0 var(--ansb);white-space:nowrap}}
.reveal:active{{transform:translateY(2px);box-shadow:none}}
/* まとめ */
ul.timeline li{{margin-left:.8em;background:var(--cl);border-radius:16px;padding:.6em .5em;font-weight:700}}
.feel{{text-orientation:upright;font-size:1.4em;line-height:1;margin-bottom:.35em;display:inline-block}}
.ending{{margin-left:1.2em;font-weight:900;color:#1f8a4c;font-size:1.1em}}
/* ヒント */
.hint{{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);writing-mode:horizontal-tb;
  background:#3b3024;color:#fff;border-radius:999px;padding:8px 16px;font-size:13px;font-weight:700;opacity:.92;animation:bob 1.2s ease-in-out infinite;pointer-events:none;white-space:nowrap}}
.hint.gone{{display:none}}
@keyframes bob{{0%,100%{{transform:translate(-50%,0)}}50%{{transform:translate(-50%,-6px)}}}}
@media (max-width:600px){{
  header.top{{gap:6px 8px}}
  .ttl{{flex-basis:100%}}
  nav.chips{{margin-left:0;flex:1 1 0;min-width:0;flex-wrap:nowrap;overflow-x:auto;padding-bottom:2px;scrollbar-width:none}}
  nav.chips::-webkit-scrollbar{{display:none}}
  #allbtn{{flex:none;font-size:12px;padding:4px 10px}}
  main.book{{padding:12px 14px}}
  .card{{padding:18px 18px;border-radius:18px;margin-left:18px}}
  .ttl{{font-size:15px}}
}}
</style>
</head>
<body>
<header class="top">
  <div class="ttl"><span class="badge">{html.escape(badge)}</span>{html.escape(main_title)}</div>
  <nav class="chips">{nav}</nav>
  <button id="allbtn" type="button">答えをぜんぶ見る</button>
</header>
<div class="bar"><i id="prog"></i></div>
<main class="book" id="book">
{"".join(body)}
</main>
<div class="hint" id="hint">👈 左にスクロールして読んでいこう</div>
<script>
(function(){{
  var book=document.getElementById('book'),prog=document.getElementById('prog'),hint=document.getElementById('hint');
  // マウスホイールの上下 → 左右スクロール
  book.addEventListener('wheel',function(e){{
    if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){{ book.scrollLeft-=e.deltaY; e.preventDefault(); }}
  }},{{passive:false}});
  function upd(){{
    var max=book.scrollWidth-book.clientWidth; var x=Math.abs(book.scrollLeft);
    prog.style.width=(max>0?Math.min(100,x/max*100):0)+'%';
    if(x>40) hint.classList.add('gone');
  }}
  book.addEventListener('scroll',upd); window.addEventListener('resize',upd); upd();
  // 答えをぜんぶ見る／かくす（個別のタップはCSSだけで動く）
  var all=document.getElementById('allbtn'),shown=false;
  all.addEventListener('click',function(){{
    shown=!shown;
    document.querySelectorAll('.tg').forEach(function(c){{ c.checked=shown; }});
    all.textContent=shown?'答えをかくす':'答えをぜんぶ見る';
  }});
  // 問番号ジャンプ（縦書きなので、カードの右端を画面の右端にそろえる）
  function jump(sel,smooth){{
    var t=document.querySelector(sel); if(!t) return;
    var pad=parseFloat(getComputedStyle(book).paddingRight)||0;
    var d=t.getBoundingClientRect().right-(book.getBoundingClientRect().right-pad);
    book.scrollBy({{left:d,top:0,behavior:smooth?'smooth':'auto'}});
    hint.classList.add('gone');
  }}
  document.querySelectorAll('.chip').forEach(function(a){{
    a.addEventListener('click',function(e){{ e.preventDefault(); jump(a.getAttribute('href'),true); }});
  }});
  // 右端（はじまり）から表示。#q3 のように指定があればそこへ
  function start(){{ if(location.hash){{ jump(location.hash,false); }} else {{ book.scrollLeft=0; }} upd(); }}
  start(); window.addEventListener('load',start);
}})();
</script>
</body>
</html>
"""
open(out_path, "w", encoding="utf-8").write(page)
print("sections:", [(s["kind"], s["num"], len(s["blocks"])) for s in sections])
print("bytes:", len(page.encode()))
