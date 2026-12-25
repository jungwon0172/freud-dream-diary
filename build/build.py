#!/usr/bin/env python3
"""프로이트 꿈해몽 정적 사이트 생성기. 저장소 맨 위에서 python3 build/build.py 로 실행합니다."""
import datetime, hashlib, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = ROOT / 'build' / 'content'
SITE = 'https://freud-dream-diary.vercel.app'
NAME = '프로이트 꿈해몽'
PUB = 'ca-pub-2557338953436433'
NAVER = '30f163752dcf92d11ac6ed34891c3cf5f32267b7'
MAIL = 'yjw2172@naver.com'
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
ORG = {'@type': 'Organization', '@id': SITE + '/#org', 'name': NAME, 'url': SITE + '/', 'email': MAIL}
E = html.escape

CATS = [('동물', 'animal'), ('자연/재난', 'nature'), ('신체', 'body'), ('관계/사람', 'people'),
        ('재물/행운', 'fortune'), ('학업/일상', 'daily'), ('초자연', 'supernatural'), ('감정/상황', 'emotion')]
CATID = dict(CATS)


def read(p):
    return (C / p).read_text(encoding='utf-8')


# ---------- 글 읽기 ----------
def blocks(text):
    cur = None
    for line in text.splitlines():
        if line.startswith('@'):
            if cur: yield cur
            cur = [line[1:], []]
        elif line.strip() and cur:
            cur[1].append(line)
    if cur: yield cur


def kv(lines):
    out = {}
    for l in lines:
        k, v = l.split(':', 1)
        out.setdefault(k.strip(), []).append(v.strip())
    return out


def pair(s):
    a, b = s.split('::', 1)
    return [a.strip(), b.strip()]


ICON = dict(l.split('|', 1) for l in read('icons.txt').splitlines() if l.strip())
TAG = {}
for l in read('tags.txt').splitlines():
    if l and l[0] != '#':
        s, theme, grp, who, act, mood, keys = l.split('|')
        TAG[s] = dict(theme=theme, grp=grp, who=who.split(','), act=act.split(','), mood=mood.split(','), kw=keys.split(','))


def short(t):
    t = re.sub(r'\s*\(.*?\)', '', t)
    return t.split(' / ')[0].strip()


DREAMS = {}
extra = {h: kv(b) for h, b in blocks(read('extra28.txt'))}
for s, b in json.loads(read('base.json')).items():
    x = extra[s]
    DREAMS[s] = dict(slug=s, title=b['title'], cat=b['cat'], alias=b['aliases'], sum=b['summary'], h1=b['h1'], ptitle=b['ptitle'],
                     desc=b['desc'], trad=b['trad'] + b['cult'], scene=b['scene'], feel=b['feel'], freud=b['freud'], F=x['F'][0],
                     J=x['J'][0], R=b['res'], q=b['q'], act=b['act'], mix=b['mix'], rel=b['rel'], pro=b['pro'], faq=b['faq'],
                     N=x.get('N', [''])[0], three=x['3'][0].split('|'), O=x['O'][0], G=x['G'][0], B=x['B'][0], W=x['W'][0])
for f in ('new_a.txt', 'new_b.txt', 'new_c.txt'):
    for h, b in blocks(read(f)):
        s, title, cat, al, pt = h.split('|')
        k = kv(b)
        sc = [pair(v) for v in k['s']]
        desc = f"{k['S'][0]} {sc[0][0]}, {sc[1][0]} 등 상황별 풀이와 유래, 프로이트와 융의 관점을 나누어 정리했습니다."
        DREAMS[s] = dict(slug=s, title=title, cat=cat, alias=[a.strip() for a in al.split(',')], sum=k['S'][0], h1=title + ' 해몽',
                         ptitle=f'{pt} | {NAME}', desc=desc, trad=k['T'], scene=sc, feel=[pair(v) for v in k['f']], freud=[], F=k['F'][0],
                         J=k['J'][0], R=k['R'], q=k['q'], act=k['A'], mix=k['X'], rel=[r.strip() for r in k['r'][0].split(',')], pro=k['P'],
                         faq=[pair(v) for v in k['Q']], N=k.get('N', [''])[0], three=k['3'][0].split('|'), O=k['O'][0], G=k['G'][0],
                         B=k['B'][0], W=k['W'][0])
for s, d in DREAMS.items():
    d['short'] = short(d['title'])
    d.update(TAG[s])

SCENES = {}
for h, b in blocks(read('scenes.txt')):
    s, t, parent = h.split('|')
    k = kv(b)
    SCENES[s] = dict(slug=s, title=t, parent=parent, S=k['S'][0], N=k.get('N', [''])[0], p=k['p'], v=[pair(x) for x in k['v']], M=k['M'], c=k['c'])

ARTS = {}
for h, b in blocks(read('articles.txt')):
    s, t, pt, tag = h.split('|')
    a = dict(slug=s, title=t, ptitle=f'{pt} | {NAME}', tag=tag, sec=[], S='', R=[], B=[])
    for l in b:
        if l.startswith('S: '): a['S'] = l[3:]
        elif l.startswith('R: '): a['R'] = [x.strip().split('|') for x in l[3:].split(',')]
        elif l.startswith('B: '): a['B'] = [x.strip() for x in l[3:].split(',')]
        elif l.startswith('# '): a['sec'].append([l[2:], []])
        else: a['sec'][-1][1].append(l)
    ARTS[s] = a

TERMS = [l.split('|') for l in read('terms.txt').splitlines() if l.strip()]
SRC, SRCG = {}, []
for l in read('sources.txt').splitlines():
    if l.startswith('#'): SRCG.append([l[1:], []])
    elif l.strip():
        i, t, use, url, lab = l.split('|')
        SRC[i] = (t, use, url, lab)
        SRCG[-1][1].append(i)
TAEMONG = [l.split('|') for l in read('taemong.txt').splitlines() if l.strip()]
META = json.loads(read('static/meta.json'))

# ---------- 본문 속 출처와 쉬운 말 ----------
CITES = [('한국민족문화대백과사전', 'encyk-dream'), ('『꿈의 해석』', 'freud1900'), ('레본수오', 'revonsuo'), ('홉슨', 'hobson'), ('솜스', 'solms'),
         ('닐슨', 'nielsen2003'), ('워커', 'walker'), ('슈레들', 'schredl2018'), ('샤플리스', 'sharpless'), ('에바 머진', 'murzyn'), ('슈비츠게벨', 'schwitz'),
         ('손더스', 'saunders'), ('미국수면의학회', 'aasm'), ('셀터먼', 'selterman'), ('디멘트', 'dement'), ('아브라함', 'abraham'),
         ('「두려운 낯섦」', 'freud1919'), ('「성격과 항문 성애」', 'freud1908'), ('도라', 'freud1905'), ('꼬마 한스', 'freud1909'), ('『쾌락 원칙을 넘어서』', 'freud1920')]
GL_ALWAYS = ['압축', '전치', '소원성취', '낮의 잔재', '현재몽', '잠재몽', '렘수면', '위협 시뮬레이션', '페르소나', '연속성 가설', '자각몽', '가위눌림']
GL_JUNG = ['원형', '그림자', '보상', '투사']
TID = {t[0]: t for t in TERMS}


class Page:
    """한 쪽을 만드는 동안 이미 링크한 출처와 용어를 기억합니다."""
    def __init__(self, depth):
        self.R = '../' if depth else ''
        self.cited, self.termed = [], set()

    def t(self, s, jung=False, enc='encyk-dream'):
        s = E(s, quote=False)
        words = {w: ('c', i) for w, i in CITES}
        words['한국민족문화대백과사전'] = ('c', enc)
        for g in GL_ALWAYS + (GL_JUNG if jung else []): words[g] = ('g', g)
        rx = '|'.join(re.escape(w) for w in sorted(words, key=len, reverse=True))

        def sub(m):
            w = m[0]
            kind, i = words[w]
            if kind == 'c':
                if i in self.cited: return w
                self.cited.append(i)
                return f'<a class="cite" href="{self.R}sources.html#{i}">{w}</a>'
            if i in self.termed: return w
            self.termed.add(i)
            return f'<button type="button" class="gl" data-t="{TID[i][1]}">{w}</button>'
        return re.sub(rx, sub, s)


def icon(s, cls='ico'):
    return f'<svg class="{cls}" viewBox="0 0 64 64" aria-hidden="true"><path d="{ICON[s]}"/></svg>'


# ---------- 바탕 틀 ----------
OUT = {}
NAV = [('symbols.html', '해몽', 'dream'), ('interpreter.html', '맞춤 해석', 'interp'), ('diary.html', '꿈 일기', 'diary'),
       ('read/index.html', '읽을거리', 'read'), ('theory/index.html', '이론', 'theory')]
WAVE = ('<svg class="threshold" viewBox="0 0 700 64" preserveAspectRatio="none" aria-hidden="true"><path d="M0,32 L18,18 L36,46 L54,14 L72,42 L90,20 '
        'Q130,8 170,32 T250,32 Q310,54 370,30 T460,32 Q540,8 600,32 T700,32"/></svg>')
AD_JS = ("(function(){var c=null;try{c=localStorage.getItem('freud-dream-cookie-consent')}catch(e){}if(c==='essential')return;"
         "(window.adsbygoogle=window.adsbygoogle||[]).requestNonPersonalizedAds=c==='all'?0:1;"
         "var s=document.createElement('script');s.async=true;s.crossOrigin='anonymous';"
         f"s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}';document.head.appendChild(s)}})();")
PRE_JS = ("(function(){var d=document.documentElement,g=function(k){try{return localStorage.getItem(k)}catch(e){return null}};"
          "var t=g('freud.theme');if(!t)t=window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';"
          "d.setAttribute('data-theme',t);if(g('freud.big')==='1')d.setAttribute('data-big','1')})();")


def ver(name):
    f = ROOT / 'assets' / name
    return hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else '0'


def page(path, title, desc, body, active='', ads=False, og='default', ld=None, crumbs=None, js=(), noindex=False, article=True, src=True):
    depth = path.count('/')
    R = '/' if path in ('404.html', 'offline.html') else ('../' if depth else '')
    url = SITE + '/' + ('' if path == 'index.html' else path)
    lds = list(ld or [])
    crumb = ''
    if crumbs:
        crumb = f'<nav class="breadcrumb {"wrap-wide" if path == "symbols.html" else "wrap"}" aria-label="현재 위치"><a href="{R}index.html">홈</a>'
        items = [{'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': SITE + '/'}]
        for i, (n, u) in enumerate(crumbs, 2):
            crumb += f' <span>›</span> ' + (f'<a href="{R}{u}">{E(n)}</a>' if u != path else f'<span aria-current="page">{E(n)}</span>')
            items.append({'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE + '/' + u})
        crumb += '</nav>'
        lds.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items})
    h = ['<!DOCTYPE html>', '<html lang="ko">', '<head>', '<meta charset="UTF-8">',
         '<meta name="viewport" content="width=device-width, initial-scale=1.0">', f'<title>{E(title)}</title>',
         f'<meta name="description" content="{E(desc)}">']
    if noindex: h.append('<meta name="robots" content="noindex, follow">')
    else: h.append(f'<link rel="canonical" href="{url}">')
    if path in ('index.html', 'diary.html'): h.append(f'<meta name="naver-site-verification" content="{NAVER}" />')
    h += [f'<meta name="google-adsense-account" content="{PUB}">', '<meta name="theme-color" content="#e4d9bd">',
          '<link rel="icon" href="/favicon.ico" sizes="48x48">', '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
          '<link rel="apple-touch-icon" href="/apple-touch-icon.png">', f'<link rel="manifest" href="{R}manifest.webmanifest">',
          f'<script>{PRE_JS}</script>',
          '<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
          '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=swap">',
          f'<link rel="stylesheet" href="{R}assets/style.css?v={ver("style.css")}">']
    if not noindex:
        img = f'{SITE}/og/{og}.png'
        h += [f'<meta property="og:type" content="{"article" if ads and path != "index.html" else "website"}">', f'<meta property="og:site_name" content="{NAME}">',
              '<meta property="og:locale" content="ko_KR">', f'<meta property="og:title" content="{E(title)}">',
              f'<meta property="og:description" content="{E(desc)}">', f'<meta property="og:url" content="{url}">',
              f'<meta property="og:image" content="{img}">', '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
              f'<meta property="og:image:alt" content="{E(title)}">', '<meta name="twitter:card" content="summary_large_image">']
    for x in lds: h.append('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>')
    if ads: h.append(f'<script>{AD_JS}</script>')
    h.append(f'<script defer src="{R}assets/site.js?v={ver("site.js")}"></script>')
    for j in js: h.append(f'<script defer src="{R}assets/{j}?v={ver(j)}"></script>')
    h.append('</head>')
    nav = ''.join(f'<a href="{R}{u}"' + (' aria-current="page"' if k == active else '') + f'>{n}</a>' for u, n, k in NAV)
    bottom = [('index.html#search', '검색', 'M28 10a18 18 0 100 36 18 18 0 000-36M41 41l14 14', 'home'), ('find.html', '30초 찾기', ICON['late'], 'find'),
              ('interpreter.html', '해석', 'M8 12h48v32H30L18 54V44H8zM20 24h24M20 33h14', 'interp'),
              ('diary.html', '일기', 'M14 8h36v48H14zM22 8v48M30 22h12M30 32h12', 'diary'), ('saved.html', '보관함', 'M18 8h28v48L32 44 18 56z', 'saved')]
    bn = ''.join(f'<a href="{R}{u}"' + (' aria-current="page"' if k == active else '') + f'><svg viewBox="0 0 64 64" aria-hidden="true"><path d="{p}"/></svg>{n}</a>' for u, n, p, k in bottom)
    h += [f'<body data-root="{R}">', '<a class="skip" href="#main">본문 바로가기</a>', '<header class="site">',
          f'<div class="wrap-wide top-row"><a class="brand" href="{R}index.html"><svg class="mark" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 15 Q7 6 12 15 T21 12"/></svg>{NAME}</a>',
          '<div class="tools"><button type="button" id="t-big" aria-pressed="false">가+<span class="lbl"> 큰 글씨</span></button><button type="button" id="t-dark" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 3a9 9 0 010 18z" fill="currentColor"/></svg><span class="lbl"> 어두운 화면</span></button></div></div>',
          f'<nav class="main-nav" aria-label="주 메뉴"><div class="wrap-wide">{nav}</div></nav>', '</header>', crumb, f'<main id="main" tabindex="-1">', body, '</main>',
          '<footer class="site"><div class="wrap-wide">',
          f'<p class="foot-note">이 사이트의 풀이는 전통문화와 이론을 소개하는 읽을거리이며, 진단이나 예언이 아닙니다. 악몽이나 마음의 어려움이 이어진다면 <a href="{R}nightmare.html">도움받는 방법</a>을 확인해 주세요.</p>',
          f'<nav aria-label="사이트 정보"><a href="{R}about.html">소개</a><a href="{R}guide.html">해몽 읽는 법</a><a href="{R}glossary.html">쉬운 말 풀이</a><a href="{R}saved.html">내 보관함</a><a href="{R}editorial.html">편집 방침</a><a href="{R}sources.html">참고 출처</a><a href="{R}contact.html">문의</a><a href="{R}privacy.html">개인정보처리방침</a><a href="{R}terms.html">이용약관</a><button type="button" id="cc-open">쿠키 설정</button></nav>',
          f'<p class="small">© 2026 {NAME}</p></div></footer>', f'<nav class="bottom" aria-label="빠른 메뉴">{bn}</nav>', '</body>', '</html>', '']
    OUT[path] = '\n'.join(x for x in h if x)


# ---------- 고친 날: 내용이 바뀐 쪽만 새 날짜 ----------
DF = C / 'dates.json'
DATES = json.loads(DF.read_text()) if DF.exists() else {}


def dated(path, payload):
    sig = hashlib.md5(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    if DATES.get(path, {}).get('sig') != sig: DATES[path] = {'sig': sig, 'date': TODAY}
    return DATES[path]['date']


def kdate(d):
    y, m, dd = d.split('-')
    return f'{int(y)}년 {int(m)}월 {int(dd)}일'


def article_ld(path, title, desc, date, og):
    return {'@context': 'https://schema.org', '@type': 'Article', 'headline': title, 'description': desc, 'inLanguage': 'ko-KR', 'dateModified': date,
            'image': f'{SITE}/og/{og}.png', 'mainEntityOfPage': f'{SITE}/{path}', 'author': ORG, 'publisher': ORG}


def actions(path, title):
    return (f'<div class="acts"><button class="btn small ghost" type="button" data-save="{path}" data-title="{E(title)}" aria-pressed="false">☆ 저장</button>'
            f'<button class="btn small ghost" type="button" data-share>공유</button></div>')


def refs(pg, extra_ids=()):
    ids = []
    for i in list(extra_ids) + pg.cited:
        if i not in ids: ids.append(i)
    if not ids: return ''
    li = ''.join(f'<li><a href="{pg.R}sources.html#{i}">{E(SRC[i][0])}</a></li>' for i in ids)
    return f'<h2 id="ref">이 글이 참고한 자료</h2><ul class="plain-list small">{li}</ul>'


def toc(items):
    return '<details class="toc" open><summary>이 글의 차례</summary><ol>' + ''.join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in items) + '</ol></details>'


def dcard(s, R='', extra=''):
    d = DREAMS[s]
    return (f'<a class="card dcard" href="{R}dream/{s}.html"{extra}>{icon(s)}<span><b>{E(d["short"])}</b><span class="small">{E(d["sum"])}</span></span></a>')


KIND = {'trad': '전해지는 말', 'theory': '이론', 'jung': '이론', 'res': '연구 결과'}
ORD = [['trad', 'why', 'scene', 'feel', 'freud', 'jung', 'res', 'mix', 'q', 'faq'],
       ['scene', 'trad', 'why', 'freud', 'jung', 'feel', 'res', 'q', 'mix', 'faq'],
       ['trad', 'scene', 'why', 'res', 'feel', 'freud', 'jung', 'q', 'mix', 'faq'],
       ['why', 'trad', 'scene', 'feel', 'res', 'freud', 'jung', 'mix', 'q', 'faq']]
HEAD = {'trad': ['전통 해몽에서는 이렇게 봅니다', '옛사람들은 어떻게 풀었을까', '전해 오는 풀이', '전통 풀이의 바탕'],
        'why': ['왜 이렇게 풀이할까, 풀이는 왜 갈릴까', '풀이의 유래와 엇갈리는 이유', '좋은 꿈이라는 말과 조심하라는 말', '이 풀이는 어디서 왔을까'],
        'scene': ['상황별로 보면', '내 꿈과 가장 가까운 장면', '장면마다 달라지는 뜻', '어떤 장면이었나요'],
        'feel': ['깨었을 때의 기분으로 보면', '느낌이 알려 주는 것', '그때 어떤 기분이었나요', '감정을 기준으로 읽기'],
        'freud': ['프로이트가 실제로 한 말', '프로이트는 무엇이라고 썼을까', '프로이트의 책에는', '프로이트의 설명과 뒤의 해석'],
        'jung': ['융이라면 이렇게 물었을 것', '융의 눈으로 다시 보기', '다른 관점: 융', '융과 함께 읽기'],
        'res': ['꿈 연구가 말하는 것', '연구에서 확인된 만큼만', '과학은 어디까지 알고 있을까', '수면과 꿈 연구에서는'],
        'mix': ['함께 나온 것이 있다면', '다른 상징과 만났을 때', '같이 나온 꿈', '조합해서 읽기'],
        'q': ['스스로 물어볼 것과 오늘 해 볼 일', '내 이야기로 바꾸는 질문', '답을 찾는 질문', '오늘의 작은 실천'],
        'faq': ['자주 묻는 질문', '많이 궁금해하는 것', '짧게 답하면', '이런 것도 물어봅니다']}
pro_count = {}
for d in DREAMS.values():
    for p in d['pro']: pro_count[p] = pro_count.get(p, 0) + 1

# ---------- 꿈 63쪽 ----------
SLUGS = list(DREAMS)
for n, s in enumerate(SLUGS):
    d, path, pg = DREAMS[s], f'dream/{s}.html', Page(1)
    lay = (n * 7 + n // 5) % 4
    kids = [x for x in SCENES.values() if x['parent'] == s]
    enc = 'encyk-guryeongi' if s == 'snake' else 'encyk-taemong' if s in ('baby', 'fruit') else 'encyk-munhui' if s == 'toilet' else 'encyk-dream'
    para = lambda xs, **k: ''.join(f'<p>{pg.t(x, enc=enc, **k)}</p>' for x in xs)
    sec = {}

    def make(key):
        if key == 'trad': return para(d['trad'])
        if key == 'why':
            return (para([d['O']]) + f'<div class="split"><div><b>좋게 보는 풀이</b><p>{pg.t(d["G"])}</p></div><div><b>조심하라는 풀이</b><p>{pg.t(d["B"])}</p></div></div>'
                    f'<p><b>갈리는 까닭.</b> {pg.t(d["W"], enc=enc)}</p>')
        if key == 'scene':
            x = ''.join(f'<details class="fold"{" open" if i == 0 else ""}><summary>{E(a)}</summary><p>{pg.t(b)}</p></details>' for i, (a, b) in enumerate(d['scene']))
            if kids: x += '<p class="more">더 자세히: ' + ' · '.join(f'<a href="../scene/{k["slug"]}.html">{E(k["title"])}</a>' for k in kids) + '</p>'
            return x
        if key == 'feel': return '<dl class="feel">' + ''.join(f'<dt>{E(a)}</dt><dd>{pg.t(b)}</dd>' for a, b in d['feel']) + '</dl>'
        if key == 'freud':
            x = para([d['F']])
            if d['freud']: x += '<h3>뒤의 해석까지 함께 보면</h3>' + para(d['freud'])
            return x
        if key == 'jung': return para([d['J']], jung=True)
        if key == 'res': return para(d['R'])
        if key == 'mix': return para(d['mix']) + f'<p class="more"><a href="../combine.html?a={s}">다른 꿈과 조합해 보기</a></p>'
        if key == 'q': return '<ul class="plain-list">' + ''.join(f'<li>{E(x)}</li>' for x in d['q']) + '</ul>' + para(d['act'])
        if key == 'faq': return ''.join(f'<h3 class="qa-q">{E(a)}</h3><p>{pg.t(b)}</p>' for a, b in d['faq'])
    order = ORD[lay]
    htmls, tl = [], []
    kindof = {'trad': 'trad', 'why': 'trad', 'freud': 'theory', 'jung': 'jung', 'res': 'res'}
    for k in order:
        t = HEAD[k][(lay + n // 3) % 4]
        if k == 'jung' and '융' not in d['J']: t = '다른 관점으로 보기'
        tl.append((k, t))
        kd = kindof.get(k)
        badge = f'<span class="badge">{KIND[kd]}</span>' if kd else ''
        htmls.append(f'<section class="view {("v-" + kd) if kd else ""}" id="{k}">{badge}<h2>{t}</h2>{make(k)}</section>')
    pro = ''
    if all(pro_count[p] == 1 for p in d['pro']): pro = f'<p class="help">{pg.t(d["pro"][0])} <a href="../nightmare.html">도움받는 방법</a></p>'
    date = dated(path, [d, kids and [k['slug'] for k in kids], 1])
    head = d['short']
    body = (f'<article class="wrap article-body"><div class="art-head">{icon(s, "ico big")}<div><p class="eyebrow"><a href="../symbols.html#cat-{CATID[d["cat"]]}">{d["cat"]}</a></p>'
            f'<h1>{E(d["h1"])}</h1></div></div><p class="lede">{E(d["sum"])}</p><p class="article-meta">고친 날 {kdate(date)}</p>'
            + (f'<div class="calm"><strong>먼저 안심하세요.</strong> {E(d["N"])}</div>' if d['N'] else '')
            + f'<div class="three"><p><b>전해지는 말</b> {E(d["three"][0])}</p><p><b>마음으로 보면</b> {E(d["three"][1])}</p><p><b>오늘 할 일</b> {E(d["three"][2])}</p></div>'
            + actions(path, head) + toc(tl) + ''.join(htmls) + pro
            + f'<div class="card next"><h2>이 꿈을 내 이야기로</h2><p><a class="btn small" href="../interpreter.html?dream={s}">맞춤 해석 보기</a> <a class="btn small ghost" href="../associate.html?dream={s}">자유연상 해 보기</a> <a class="btn small ghost" href="../diary.html?dream={s}">일기에 적기</a></p></div>'
            + refs(pg, ['freud1900']) + '<h2 id="rel">함께 읽는 꿈</h2><div class="grid-3">' + ''.join(dcard(r, '../') for r in d['rel']) + '</div></article>')
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in d['faq']]}
    page(path, d['ptitle'], d['desc'], body, 'dream', True, s, [article_ld(path, d['h1'], d['desc'], date, s), faq],
         [('꿈해몽 목록', 'symbols.html'), (head, path)])

# ---------- 상황별 20쪽 ----------
for s, x in SCENES.items():
    path, pg, d = f'scene/{s}.html', Page(1), DREAMS[x['parent']]
    date = dated(path, x)
    sib = [k for k in SCENES.values() if k['parent'] == x['parent'] and k['slug'] != s]
    body = (f'<article class="wrap article-body"><div class="art-head">{icon(x["parent"], "ico big")}<div><p class="eyebrow">{E(d["short"])}의 한 장면</p><h1>{E(x["title"])} 해몽</h1></div></div>'
            f'<p class="lede">{E(x["S"])}</p><p class="article-meta">고친 날 {kdate(date)}</p>' + (f'<div class="calm"><strong>먼저 안심하세요.</strong> {E(x["N"])}</div>' if x['N'] else '')
            + actions(path, x['title']) + ''.join(f'<p>{pg.t(p, enc="encyk-guryeongi" if x["parent"] == "snake" else "encyk-dream")}</p>' for p in x['p'])
            + '<h2 id="cond">조건에 따라 달라지는 풀이</h2><div class="tbl"><table><thead><tr><th>꿈속 장면</th><th>읽는 방법</th></tr></thead><tbody>'
            + ''.join(f'<tr><td>{E(a)}</td><td>{pg.t(b)}</td></tr>' for a, b in x['v']) + '</tbody></table></div>'
            + '<h2 id="mind">마음의 언어로 옮기면</h2>' + ''.join(f'<p>{pg.t(m)}</p>' for m in x['M'])
            + '<h2 id="ask">나에게 물어보기</h2><ul class="plain-list">' + ''.join(f'<li>{E(c)}</li>' for c in x['c']) + '</ul>'
            + f'<p><a class="btn small" href="../diary.html?dream={x["parent"]}">답을 일기에 적기</a></p><h2>이어서 읽기</h2><div class="grid-3">' + dcard(x['parent'], '../')
            + ''.join(f'<a class="card dcard" href="{k["slug"]}.html">{icon(k["parent"])}<span><b>{E(k["title"])}</b><span class="small">{E(k["S"])}</span></span></a>' for k in sib[:2])
            + (''.join(dcard(r, '../') for r in d['rel'][:2 - len(sib[:2])])) + '</div>' + refs(pg) + '</article>')
    desc = f'{x["S"]} {x["v"][0][0]}, {x["v"][1][0]} 등 조건별로 나누어 풀었습니다.'
    page(path, f'{x["title"]} 해몽 | {NAME}', desc, body, 'dream', True, x['parent'],
         [article_ld(path, x['title'] + ' 해몽', desc, date, x['parent'])], [('꿈해몽 목록', 'symbols.html'), (d['short'], f'dream/{x["parent"]}.html'), (x['title'], path)])

# ---------- 읽을거리 ----------
def rel(pg, u):
    return pg.R + u


for s, a in ARTS.items():
    path, pg = f'read/{s}.html', Page(1)
    date = dated(path, a)
    enc = next((b for b in a['B'] if b.startswith('encyk')), 'encyk-dream')
    secs = ''.join(f'<h2 id="s{i}">{E(h)}</h2>' + ''.join(f'<p>{pg.t(p, jung=s == "freud-and-jung", enc=enc)}</p>' for p in ps) for i, (h, ps) in enumerate(a['sec'], 1))
    mins = max(2, round(sum(len(p) for _, ps in a['sec'] for p in ps) / 500))
    body = (f'<article class="wrap article-body"><p class="eyebrow">{a["tag"]}</p><h1>{E(a["title"])}</h1><p class="lede">{E(a["S"])}</p>'
            f'<p class="article-meta">고친 날 {kdate(date)} · 읽는 데 약 {mins}분</p>' + actions(path, a['title']) + toc([(f's{i}', h) for i, (h, _) in enumerate(a['sec'], 1)]) + secs
            + refs(pg, a['B']) + '<h2>이어서 읽기</h2><ul class="plain-list">' + ''.join(f'<li><a href="{rel(pg, u)}">{E(t)}</a></li>' for u, t in a['R']) + '</ul></article>')
    desc = a['S'] + ' ' + ', '.join(h for h, _ in a['sec'][:3]) + '을 차례로 다룹니다.' if len(a['S']) < 70 else a['S']
    page(path, a['ptitle'], desc, body, 'read', True, 'read', [article_ld(path, a['title'], desc, date, 'read')], [('읽을거리', 'read/index.html'), (a['title'], path)])
groups = {}
for a in ARTS.values(): groups.setdefault(a['tag'], []).append(a)
body = ('<div class="wrap article-body"><h1>꿈에 관한 읽을거리</h1><p class="lede">해몽을 찾다가 생기는 궁금증을 모았습니다. 태몽의 역사, 가위눌림, 예지몽의 심리까지 한 편에 3분 안팎이면 읽습니다.</p>'
        '<div class="grid-2"><a class="card" href="../taemong.html"><b>태몽 상징 모음</b><span class="small">상징 30가지와 전해지는 풀이</span></a><a class="card" href="../nightmare.html"><b>악몽과 잠 때문에 힘들 때</b><span class="small">지금 할 수 있는 일과 상담 창구</span></a></div>'
        + ''.join(f'<h2>{g}</h2><div class="grid-2">' + ''.join(f'<a class="card" href="{a["slug"]}.html"><b>{E(a["title"])}</b><span class="small">{E(a["S"])}</span></a>' for a in xs) + '</div>' for g, xs in groups.items()) + '</div>')
page('read/index.html', f'꿈 이야기 읽을거리 — 태몽·가위눌림·자각몽·예지몽 | {NAME}', '태몽 문화, 되풀이되는 꿈, 가위눌림, 자각몽, 예지몽의 심리처럼 꿈을 둘러싼 궁금증을 출처와 함께 풀어 쓴 글 15편입니다.', body, 'read', True, 'read',
     crumbs=[('읽을거리', 'read/index.html')])


# ---------- 기존 쪽 ----------
def static(name):
    x = read(f'static/{name}.html')
    x = re.sub(r'<nav class="breadcrumb".*?</nav>', '', x, flags=re.S)
    x = re.sub(r'<h1 style="[^"]*"', '<h1', x)
    x = re.sub(r' style="[^"]*"', '', x)
    x = re.sub(r'<div class="disclaimer">.*?</div>', '', x, flags=re.S)
    return x.replace('class="section wrap article-body"', 'class="wrap article-body"')


def plain(path, name, active='', ads=False, crumb=None, js=(), wrap=False, sub=None, ldtype='WebPage'):
    b = static(name)
    if sub: b = sub(b)
    if wrap: b = f'<article class="wrap article-body">{b}</article>'
    m = META.get(path[:-5]) or EXTRA[path]
    date = dated(path, b)
    b = re.sub(r'최종 업데이트 \d{4}-\d\d-\d\d', '고친 날 ' + kdate(date), b)
    ld = [{'@context': 'https://schema.org', '@type': ldtype, 'name': m['title'].split(' | ')[0], 'url': f'{SITE}/{path}', 'description': m['desc'], 'inLanguage': 'ko-KR', 'dateModified': date, 'publisher': ORG}]
    if path.startswith('theory/') and 'index' not in path: ld = [article_ld(path, m['title'].split(' | ')[0], m['desc'], date, 'theory')]
    cr = [(crumb, path)] if isinstance(crumb, str) else crumb
    page(path, m['title'], m['desc'], b, active, ads, 'theory' if path.startswith('theory') else m.get('og', 'default'), ld, cr, js)


EXTRA = {
    'nightmare.html': dict(title=f'악몽 계속 꿀 때 대처법 · 상담 창구 | {NAME}', desc='악몽에서 깼을 때 바로 할 일, 결말을 바꾸는 연습, 진료가 필요한 기준, 109와 1577-0199 같은 상담 전화까지 차례로 정리했습니다.'),
    'taemong.html': dict(title=f'태몽 종류와 뜻 모음 · 동물·과일·해와 달 태몽 | {NAME}', desc='용, 호랑이, 복숭아, 해와 달처럼 태몽에 자주 나오는 상징 30가지와 전해지는 풀이를 모았습니다. 아들 딸 속설이 지역마다 다른 이유도 설명합니다.', og='baby')}
plain('about.html', 'about', crumb='소개', ldtype='AboutPage')
plain('editorial.html', 'editorial', crumb='편집 방침')
plain('contact.html', 'contact', crumb='문의', wrap=True, ldtype='ContactPage')
plain('privacy.html', 'privacy', crumb='개인정보처리방침', wrap=True)
plain('terms.html', 'terms', crumb='이용약관', wrap=True)
plain('guide.html', 'guide', 'dream', True, '해몽 읽는 법')
plain('nightmare.html', 'nightmare', 'read', False, '악몽 도움', wrap=True)
tm = ''.join(f'<div class="tm" data-k="{k}">' + (icon(s) if s else '<span class="ico dot" aria-hidden="true"></span>') + f'<div><b>{E(n)}</b><p>{E(t)}' + (f' <a href="dream/{s}.html">{E(DREAMS[s]["short"])}</a>' if s else '') + '</p></div></div>' for n, k, t, s in TAEMONG)
plain('taemong.html', 'taemong', 'read', True, '태몽 모음', wrap=True, sub=lambda b: b.replace('{TAEMONG}', tm))
plain('theory/index.html', 'theory-index', 'theory', True, '이론 노트')
for t, n in [('condensation', '압축'), ('displacement', '전치'), ('wish-fulfillment', '소원성취'), ('day-residue', '낮의 잔재')]:
    plain(f'theory/{t}.html', f'theory-{t}', 'theory', True, [('이론 노트', 'theory/index.html'), (n, f'theory/{t}.html')])


def src_html(b):
    out = '<div class="wrap article-body"><h1>참고 출처</h1><p class="lede">해몽과 이론 글에서 언급한 정신분석 저작, 꿈·수면 연구, 한국의 꿈 문화 자료입니다. 어떤 내용에 쓰였는지 함께 적었습니다.</p>'
    for g, ids in SRCG:
        out += f'<h2>{g}</h2><ul class="src">'
        for i in ids:
            t, use, url, lab = SRC[i]
            out += f'<li id="{i}"><b>{E(t)}</b><span>{E(use)}' + (f' <a href="{url}" target="_blank" rel="noopener">{lab} 보기</a>' if url else '') + '</span></li>'
        out += '</ul>'
    return out + b[b.index('<h2>전통 해몽에 관하여'):].replace('</section>', '</div>')


plain('sources.html', 'sources', crumb='참고 출처', sub=src_html)

# 쉬운 말 풀이
body = ('<div class="wrap article-body"><h1>쉬운 말 풀이</h1><p class="lede">해몽 글에 나오는 어려운 말을 한두 문장으로 풀었습니다. 글 속에서 점선이 그어진 낱말을 눌러도 같은 설명이 나옵니다.</p><dl class="gloss">'
        + ''.join(f'<dt id="{i}">{E(n)}</dt><dd>{E(m)} <a href="{l}">자세히</a></dd>' for n, i, m, l in TERMS) + '</dl></div>')
dated('glossary.html', body)
page('glossary.html', f'꿈해몽 쉬운 말 풀이 — 압축·전치·렘수면·원형 | {NAME}', '압축, 전치, 낮의 잔재, 렘수면, 원형, 그림자처럼 꿈 해석 글에 나오는 낱말 17개를 쉬운 말로 풀었습니다.', body, 'theory', False, crumbs=[('쉬운 말 풀이', 'glossary.html')])

# 전체 목록
body = ('<div class="wrap-wide"><div class="hero"><h1>꿈해몽 전체 목록</h1><p class="lede">꿈 63개와 상황별 장면 20개를 분류해 두었습니다. 기억나는 문장을 그대로 적어도 찾아 드립니다.</p></div>{SEARCH}'
        '<div class="chip-row jump">' + ''.join(f'<a class="chip" href="#cat-{i}">{n}</a>' for n, i in CATS) + '<a class="chip" href="#scenes">상황별 장면</a></div>'
        + ''.join(f'<section class="cat" id="cat-{i}"><h2>{n} <span class="small">{sum(d["cat"] == n for d in DREAMS.values())}개</span></h2><div class="grid-3">' + ''.join(dcard(s) for s, d in DREAMS.items() if d['cat'] == n) + '</div></section>' for n, i in CATS)
        + '<section class="cat" id="scenes"><h2>상황별 장면 <span class="small">20개</span></h2><div class="grid-3">' + ''.join(f'<a class="card dcard" href="scene/{s}.html">{icon(x["parent"])}<span><b>{E(x["title"])}</b><span class="small">{E(x["S"])}</span></span></a>' for s, x in SCENES.items()) + '</div></section></div>')
SEARCH = ('<div class="search" id="search" role="search"><label for="q" class="field-label">꿈에서 본 것을 적어 보세요</label><div class="search-row"><input type="text" id="q" autocomplete="off" enterkeyhint="search" placeholder="예: 뱀이 집에 들어왔어요"><button type="button" class="btn ghost mic" id="q-mic" hidden>말로 찾기</button></div>'
          '<div class="chip-row pop" id="pop">' + ''.join(f'<button class="chip" type="button" data-q="{q}">{q}</button>' for q in ['뱀꿈', '돈꿈', '이빨 빠지는 꿈', '돼지꿈', '물꿈', '쫓기는 꿈', '전 애인', '태몽']) + '</div><p id="q-count" class="small" aria-live="polite"></p><div id="q-res"></div></div>')
il = {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': d['h1'], 'url': f'{SITE}/dream/{s}.html'} for i, (s, d) in enumerate(DREAMS.items(), 1)]}
dated('symbols.html', body)
page('symbols.html', META['symbols']['title'], META['symbols']['desc'], body.replace('{SEARCH}', SEARCH), 'dream', False, ld=[il], crumbs=[('꿈해몽 목록', 'symbols.html')], js=['data.js', 'search.js'])

# 첫 화면
old = static('index')
diff = old[old.index('<h2>전통 해몽, 프로이트, 수면'):]
diff = diff[:diff.index('</section>')].replace('</div>', '', 1)
pop = ['snake', 'money', 'teeth', 'pig', 'falling', 'chasing', 'ex', 'water', 'ancestor']
body = (f'<div class="wrap hero home"><h1>어젯밤 꿈, 무슨 의미였을까요?</h1>{SEARCH}{WAVE}'
        '<div class="quick"><a href="find.html"><b>30초 꿈 찾기</b><span>세 번만 누르면 됩니다</span></a><a href="interpreter.html"><b>맞춤 해석</b><span>기분과 상황까지 함께</span></a><a href="combine.html"><b>꿈 조합 해석</b><span>두세 가지가 같이 나왔다면</span></a><a href="diary.html"><b>한 줄 기록</b><span>잊기 전에 적기</span></a></div></div>'
        '<section class="section wrap" id="recent" hidden><h2>최근 본 꿈</h2><div class="chip-row" id="recent-list"></div></section>'
        '<section class="section wrap-wide"><h2>가장 많이 찾는 꿈해몽</h2><div class="grid-3">' + ''.join(dcard(s) for s in pop) + '</div><p class="more"><a href="symbols.html">꿈 63개 모두 보기</a></p></section>'
        '<section class="section wrap-wide"><h2>장면이 또렷하다면</h2><div class="chip-row">' + ''.join(f'<a class="chip" href="scene/{s}.html">{E(x["title"])}</a>' for s, x in SCENES.items()) + '</div></section>'
        '<section class="section wrap-wide"><h2>읽을거리</h2><div class="grid-3">' + ''.join(f'<a class="card" href="read/{s}.html"><b>{E(ARTS[s]["title"])}</b><span class="small">{E(ARTS[s]["S"])}</span></a>' for s in ['sleep-paralysis', 'taemong-culture', 'why-prophetic']) + '</div><p class="more"><a href="read/index.html">읽을거리 15편</a> · <a href="taemong.html">태몽 모음</a> · <a href="nightmare.html">악몽 도움</a></p></section>'
        f'<section class="section wrap article-body">{diff}</section>')
dated('index.html', body)
page('index.html', META['index']['title'], META['index']['desc'], body, 'home', True,
     ld=[{'@context': 'https://schema.org', '@type': 'WebSite', '@id': SITE + '/#website', 'name': NAME, 'url': SITE + '/', 'inLanguage': 'ko-KR', 'description': META['index']['desc'], 'publisher': ORG}, {'@context': 'https://schema.org', **ORG}], js=['data.js', 'search.js'])


# 도구 쪽
def tool(path, title, desc, body, active, js, crumb, noindex=False):
    dated(path, body)
    ld = [] if noindex else [{'@context': 'https://schema.org', '@type': 'WebApplication', 'name': crumb, 'url': f'{SITE}/{path}', 'inLanguage': 'ko-KR', 'description': desc, 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Web', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'KRW'}, 'publisher': ORG}]
    page(path, title, desc, body, active, False, ld=ld, crumbs=[(crumb, path)], js=js, noindex=noindex)


opts = ''.join(f'<optgroup label="{n}">' + ''.join(f'<option value="{s}">{E(d["title"])}</option>' for s, d in DREAMS.items() if d['cat'] == n) + '</optgroup>' for n, _ in CATS)
ib = static('interpreter')
ib = re.sub(r'(<select id="i-dream">).*?(</select>)', lambda m: m[1] + opts + m[2], ib, flags=re.S)
ib = ib.replace('<option value="해방감">해방감</option>', '<option value="해방감">해방감</option><option value="기쁨">기쁨</option><option value="무서움">무서움</option>')
ib = re.sub(r'<h2>이런 경우에는 전문가와 상담하세요</h2>\s*<p>.*?</p>', '<h2>꿈 때문에 잠들기 어렵다면</h2>\n<p>해석보다 잠을 돌보는 일이 먼저입니다. 지금 할 수 있는 일과 상담 창구를 <a href="nightmare.html">악몽 도움 페이지</a>에 모아 두었습니다.</p>', ib, flags=re.S)
tool('interpreter.html', META['interpreter']['title'], META['interpreter']['desc'], ib, 'interp', ['app.js', 'interpreter-data.js', 'interpreter.js'], '맞춤 해석기')

b = '''<div class="wrap article-body"><h1>30초 꿈 찾기</h1><p class="lede">무엇으로 검색할지 모르겠다면 세 가지만 골라 보세요. 가까운 꿈을 찾아 드립니다.</p>
<div class="card" id="finder"><p class="step" id="fd-step" aria-live="polite">1 / 3</p><h2 id="fd-q" class="mt-0"></h2><div class="big-choices" id="fd-opts"></div><p><button class="btn small ghost" type="button" id="fd-back" hidden>이전 질문</button></p></div>
<div id="fd-res" aria-live="polite"></div><noscript><p>이 도구는 자바스크립트가 필요합니다. <a href="symbols.html">전체 목록</a>에서 찾아보세요.</p></noscript>
<h2>어떻게 고르나요</h2><p>꿈마다 '누가 나왔나', '무슨 일이 있었나', '어떤 기분이었나'를 미리 표시해 두고, 고른 답과 많이 겹치는 순서로 보여 줍니다. 기분은 가장 강했던 것 하나만 고르면 됩니다. 결과가 마음에 들지 않으면 이전 질문으로 돌아가 바꿔 보세요.</p></div>'''
tool('find.html', f'30초 꿈 찾기 — 세 번 눌러 내 꿈 해몽 찾기 | {NAME}', '누가 나왔는지, 무슨 일이 있었는지, 어떤 기분이었는지 세 가지만 고르면 가까운 꿈해몽을 찾아 주는 무료 도구입니다.', b, 'find', ['data.js', 'find.js'], '30초 꿈 찾기')

def sel(i, label, none):
    first = '<option value="">고르지 않음</option>' if none else ''
    return f'<div><label class="field-label" for="{i}">{label}</label><select id="{i}">{first}{opts}</select></div>'


b = f'''<div class="wrap article-body"><h1>꿈 조합 해석</h1><p class="lede">꿈에는 여러 가지가 함께 나옵니다. 기억나는 것을 두세 가지 고르면 서로 어떻게 이어지는지 보여 드립니다.</p>
<div class="card"><div class="interp-grid">{sel("c-a", "첫 번째", False)}{sel("c-b", "두 번째", False)}{sel("c-c", "세 번째 (없어도 됩니다)", True)}</div><p><button class="btn" type="button" id="c-go">함께 읽기</button></p></div>
<div id="c-res" aria-live="polite"></div>
<h2>자주 함께 나오는 꿈</h2><div class="chip-row">''' + ''.join(f'<button class="chip" type="button" data-pair="{a},{c}">{E(DREAMS[a]["short"])} + {E(DREAMS[c]["short"])}</button>' for a, c in [('snake', 'water'), ('pig', 'money'), ('teeth', 'blood'), ('chasing', 'falling'), ('death', 'cry'), ('ancestor', 'food'), ('fire', 'house'), ('ex', 'wedding'), ('exam', 'late'), ('dragon', 'sea')]) + '''</div>
<h2>조합은 이렇게 읽습니다</h2><p>꿈에 나온 것마다 이 사이트가 붙인 주제어가 있습니다. 두 주제가 만났을 때의 이야기를 먼저 보여 주고, 각각의 전통 풀이와 마음의 질문을 나란히 놓습니다. 프로이트의 말을 빌리면 한 장면에 여러 생각이 겹치는 압축을 거꾸로 풀어 보는 일입니다. 정해진 답이 아니라 이야기의 첫 문장으로 읽어 주세요.</p></div>'''
tool('combine.html', f'꿈 조합 해석 — 뱀과 물, 돼지와 돈이 함께 나온 꿈 | {NAME}', '꿈에 나온 것을 두세 가지 고르면 서로 어떻게 이어지는지, 전통 풀이와 마음의 질문을 묶어 보여 주는 무료 도구입니다.', b, 'interp', ['app.js', 'data.js', 'combine.js'], '꿈 조합 해석')

b = '''<div class="wrap article-body"><h1>자유연상 안내</h1><p class="lede">프로이트가 실제로 쓴 방법은 상징 사전이 아니라 자유연상이었습니다. 떠오르는 말을 거르지 않고 적어 보도록 한 단계씩 안내합니다.</p>
<div class="card" id="as"><ol class="steps" id="as-steps"><li class="on">장면</li><li>쪼개기</li><li>떠올리기</li><li>잇기</li></ol><div id="as-body" aria-live="polite"></div></div>
<h2>왜 연상이 먼저일까</h2><p>프로이트는 <a href="sources.html#freud1900">『꿈의 해석』</a>에서 꿈을 통째로 풀지 않고 조각으로 나누어, 조각마다 떠오르는 생각을 따라갔습니다. 같은 뱀이라도 시골에서 자란 사람과 뱀을 기르는 사람의 연상은 다릅니다. 그래서 그는 상징 풀이를 보조 수단으로 두고 꿈꾼 사람의 연상을 앞세웠습니다.</p>
<h2>잘되는 요령</h2><ul class="plain-list"><li>맞춤법과 순서를 신경 쓰지 않습니다. 낱말만 적어도 됩니다.</li><li>"이건 상관없는데" 싶은 생각을 특히 적어 둡니다.</li><li>막히면 "이것을 마지막으로 본 때는?" 하고 스스로 물어봅니다.</li><li>괴로운 기억이 올라오면 멈춥니다. 혼자 끝까지 갈 필요는 없습니다. <a href="nightmare.html">도움받는 방법</a>도 있습니다.</li></ul></div>'''
tool('associate.html', f'자유연상 해 보기 — 프로이트 방식의 꿈 분석 안내 | {NAME}', '꿈의 장면을 세 조각으로 나누고 떠오르는 말을 1분씩 적으며 스스로 꿈을 풀어 보는 자유연상 안내 도구입니다. 결과는 꿈 일기에 저장됩니다.', b, 'interp', ['app.js', 'associate.js'], '자유연상 안내')

db = read('diary_tool.html')
tool('diary.html', META['diary']['title'], META['diary']['desc'], db.replace('{WAVE}', WAVE), 'diary', ['app.js', 'data.js', 'diary.js'], '꿈 일기')
b = '''<div class="wrap article-body"><h1>내 보관함</h1><p class="lede">저장한 꿈과 최근 본 꿈입니다. 이 브라우저에만 남습니다.</p><h2>저장한 글</h2><div id="sv-list" class="sv"></div><h2>최근 본 글</h2><div id="rc-list" class="sv"></div><p><button class="btn small ghost" type="button" id="rc-clear">최근 본 글 지우기</button></p></div>'''
tool('saved.html', f'내 보관함 | {NAME}', '저장한 꿈해몽과 최근 본 꿈을 모아 보는 쪽입니다.', b, 'saved', [], '내 보관함', True)
b404 = f'<div class="wrap hero"><h1>찾으시는 꿈해몽 페이지가 없어요</h1><p class="lede">주소가 바뀌었거나 삭제된 페이지일 수 있습니다. 꿈에서 본 것을 적으면 가까운 글을 찾아 드립니다.</p>{SEARCH}<p class="mt-24"><a class="btn" href="/symbols.html">꿈해몽 전체 목록 보기</a></p></div>'
page('404.html', META['404']['title'], META['404']['desc'], b404, noindex=True, js=['data.js', 'search.js'])
page('offline.html', f'인터넷이 끊겼습니다 | {NAME}', '인터넷 연결이 끊겼을 때 보이는 쪽입니다.', '<div class="wrap hero"><h1>지금은 인터넷이 끊겨 있어요</h1><p class="lede">한 번 본 글과 꿈 일기는 연결이 없어도 열립니다. 잊기 전에 먼저 적어 두세요.</p><p><a class="btn" href="/diary.html">꿈 일기 열기</a></p></div>', noindex=True)

# ---------- 자료 파일 ----------
ix = [dict(u=f'dream/{s}.html', s=s, t=d['short'], c=d['cat'], d=d['sum'], a=d['alias'], k=d['kw'], w=d['who'], v=d['act'], m=d['mood'], g=d['grp'], h=d['theme'], x=d['three'], mix=d['mix'][0]) for s, d in DREAMS.items()]
ix += [dict(u=f'scene/{s}.html', t=x['title'], c='상황별', d=x['S'], a=[], k=[], p=x['parent']) for s, x in SCENES.items()]
ix += [dict(u=f'read/{s}.html', t=a['title'], c='읽을거리', d=a['S'], a=[a['ptitle'].split(' | ')[0]], k=[]) for s, a in ARTS.items()]
ix += [dict(u='taemong.html', t='태몽 상징 모음', c='읽을거리', d='태몽에 자주 나오는 상징 30가지와 전해지는 풀이입니다.', a=['태몽', '태몽 종류'], k=['태몽']),
       dict(u='nightmare.html', t='악몽과 잠 때문에 힘들 때', c='도움', d='지금 할 수 있는 일과 상담 창구입니다.', a=['악몽', '무서운 꿈', '불면'], k=['악몽', '무서운 꿈'])]
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
(ROOT / 'assets/data.js').write_text('window.DREAMS=' + js(ix) + ';\nwindow.PAIRS=' + js(dict(l.split('|') for l in read('pairs.txt').splitlines() if l)) + ';\n', encoding='utf-8')
(ROOT / 'assets/interpreter-data.js').write_text('window.INTERP_DATA=' + js([dict(slug=s, title=d['short'], situations=d['scene'], traditional=d['trad'][0], check=d['q'], action=d['act'][0]) for s, d in DREAMS.items()]) + ';\n', encoding='utf-8')
(ROOT / 'assets/terms.json').write_text(js({i: [n, m, l] for n, i, m, l in TERMS}), encoding='utf-8')
(ROOT / 'manifest.webmanifest').write_text(json.dumps({'name': NAME, 'short_name': '꿈해몽', 'lang': 'ko', 'start_url': '/index.html', 'scope': '/', 'display': 'standalone', 'background_color': '#e4d9bd', 'theme_color': '#e4d9bd',
    'description': '꿈해몽 사전과 꿈 일기', 'icons': [{'src': '/icons/192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/icons/512.png', 'sizes': '512x512', 'type': 'image/png'}, {'src': '/icons/maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
    'shortcuts': [{'name': '한 줄 꿈 기록', 'url': '/diary.html'}, {'name': '30초 꿈 찾기', 'url': '/find.html'}]}, ensure_ascii=False, indent=1), encoding='utf-8')


# data.js 와 interpreter-data.js 의 판 번호가 바뀌었을 수 있으므로 다시 적습니다.
def rever(h):
    return re.sub(r'assets/([\w.-]+)\?v=\w+', lambda m: f'assets/{m[1]}?v={ver(m[1])}', h)


for p, h in OUT.items():
    f = ROOT / p
    f.parent.mkdir(exist_ok=True)
    f.write_text(rever(h), encoding='utf-8')
idx = [p for p in OUT if p not in ('404.html', 'offline.html', 'saved.html')]
idx.sort(key=lambda p: (p.count('/'), p != 'index.html', p))
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}/{"" if p == "index.html" else p}</loc><lastmod>{DATES[p]["date"] if p in DATES else TODAY}</lastmod></url>\n' for p in idx) + '</urlset>\n', encoding='utf-8')
DF.write_text(json.dumps(DATES, ensure_ascii=False, indent=0, sort_keys=True))

L = [f'# {NAME}', '', '> 자주 검색되는 꿈 63개를 전통 해몽, 정신분석(프로이트와 융), 꿈 연구로 나누어 풀이하는 한국어 꿈해몽 사전. 꿈 일기, 맞춤 해석, 조합 해석, 자유연상 도구를 제공한다. 풀이는 교육·오락 목적이며 예언이나 의학적 진단이 아니다.', '', '## 꿈해몽 풀이']
L += [f'- [{d["h1"]}]({SITE}/dream/{s}.html): {d["sum"]}' for s, d in DREAMS.items()] + ['', '## 상황별 장면']
L += [f'- [{x["title"]}]({SITE}/scene/{s}.html): {x["S"]}' for s, x in SCENES.items()] + ['', '## 읽을거리']
L += [f'- [{a["title"]}]({SITE}/read/{s}.html): {a["S"]}' for s, a in ARTS.items()] + [f'- [태몽 상징 모음]({SITE}/taemong.html)', f'- [악몽과 잠 때문에 힘들 때]({SITE}/nightmare.html)', '', '## 도구와 이론']
L += [f'- [{n}]({SITE}/{u})' for n, u in [('30초 꿈 찾기', 'find.html'), ('맞춤 해석기', 'interpreter.html'), ('꿈 조합 해석', 'combine.html'), ('자유연상 안내', 'associate.html'), ('꿈 일기', 'diary.html'), ('이론 노트', 'theory/index.html'), ('쉬운 말 풀이', 'glossary.html'), ('해몽 읽는 법', 'guide.html'), ('참고 출처', 'sources.html'), ('편집 방침', 'editorial.html')]]
(ROOT / 'llms.txt').write_text('\n'.join(L) + '\n', encoding='utf-8')
Fu = L[:3]
for s, d in DREAMS.items():
    Fu += ['', f'## {d["h1"]}', f'{SITE}/dream/{s}.html', '', d['sum'], '', '전통 해몽: ' + ' '.join(d['trad']), '유래: ' + d['O'], f'좋게 보는 풀이: {d["G"]} 조심하라는 풀이: {d["B"]} {d["W"]}'] + [f'- {a}: {b}' for a, b in d['scene']] + ['프로이트: ' + d['F'], '융의 관점: ' + d['J'], '연구: ' + ' '.join(d['R'])]
for s, a in ARTS.items(): Fu += ['', f'## {a["title"]}', f'{SITE}/read/{s}.html', '', a['S']] + [f'### {h}\n' + '\n'.join(ps) for h, ps in a['sec']]
(ROOT / 'llms-full.txt').write_text('\n'.join(Fu) + '\n', encoding='utf-8')
(C / 'og.json').write_text(js([dict(f=s, c=d['cat'], t=d['h1'] if len(d['h1']) < 16 else d['short'] + ' 해몽', s=d['sum'], i=ICON[s]) for s, d in DREAMS.items()]
    + [dict(f='read', c='읽을거리', t='꿈에 관한 읽을거리', s='태몽 문화, 가위눌림, 자각몽, 예지몽의 심리를 출처와 함께 읽습니다.', i=ICON['school']), dict(f='theory', c='이론', t='프로이트 꿈 이론 노트', s='압축, 전치, 소원성취, 낮의 잔재를 사례와 함께 풀었습니다.', i=ICON['lost']), dict(f='default', c='꿈해몽 검색', t='어젯밤 꿈, 무슨 의미였을까요?', s='꿈 63개를 전통 해몽과 심리학적 관점으로 나누어 풀어 드립니다.', i=ICON['flying'])]), encoding='utf-8')
print(len(OUT), '쪽 생성, sitemap', len(idx))
