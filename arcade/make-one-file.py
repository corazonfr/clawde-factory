#!/usr/bin/env python3
"""
Fuse the arcade into ONE self-contained .html file.

Each game is a full page of its own that pulls in shared CSS and JS. Here every
game's page is inlined (its <link>/<script src> replaced with the real file
contents), stashed in a <script type="text/html"> block, and shown in an iframe
via srcdoc when its card is clicked. The result needs no folders, no server and
no network: one file, double-click, play.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'neon-arcade-ONE-FILE.html')

css_game = open(os.path.join(ROOT, 'assets', 'game.css'), encoding='utf-8').read()
js_arcade = open(os.path.join(ROOT, 'assets', 'arcade.js'), encoding='utf-8').read()
css_hub = open(os.path.join(ROOT, 'assets', 'hub.css'), encoding='utf-8').read()

# catalogue entries for the games written for this pack (they live in games/)
cat = open(os.path.join(ROOT, 'assets', 'catalog.js'), encoding='utf-8').read()
entries = re.findall(r'\{[^{}]*\}', cat[cat.index('['):], re.S)

games = []
for e in entries:
    f = re.search(r"file:'(games/[^']+)'", e)
    if not f:
        continue
    g = {'file': f.group(1)}
    for key in ('title', 'emoji', 'cat', 'blurb'):
        m = re.search(key + r":\s*'((?:[^'\\]|\\.)*)'", e) or \
            re.search(key + r':\s*"((?:[^"\\]|\\.)*)"', e)
        g[key] = (m.group(1).replace("\\'", "'") if m else key)
    for key in ('c1', 'c2'):
        m = re.search(key + r":\s*'([^']+)'", e)
        g[key] = m.group(1) if m else '#7c5cff'
    m = re.search(r'tags:\[([^\]]*)\]', e)
    g['tags'] = re.findall(r"'([^']*)'", m.group(1)) if m else []
    games.append(g)

blocks, cards = [], []
for i, g in enumerate(games):
    path = os.path.join(ROOT, g['file'])
    if not os.path.exists(path):
        continue
    page = open(path, encoding='utf-8').read()
    # pull the shared files in so the page stands alone
    page = re.sub(r'<link[^>]+href="\.\./assets/game\.css"[^>]*>',
                  '<style>\n' + css_game + '\n</style>', page)
    page = re.sub(r'<script[^>]+src="\.\./assets/arcade\.js"[^>]*>\s*</script>',
                  '<script>\n' + js_arcade + '\n</script>', page)
    # the back link has nowhere to go inside an iframe; the shell provides one
    page = re.sub(r'<a class="back"[^>]*>.*?</a>', '', page, flags=re.S)
    # a literal </script> would end the block holding this page
    page = page.replace('</script>', '<\\/script>')

    blocks.append('<script type="text/html" id="g%d">%s</script>' % (i, page))
    mesh = ('radial-gradient(120%% 120%% at 20%% 10%%,%s 0%%,transparent 55%%),'
            'radial-gradient(120%% 120%% at 85%% 90%%,%s 0%%,transparent 60%%),'
            'linear-gradient(140deg,%s55,%s33)') % (g['c1'], g['c2'], g['c2'], g['c1'])
    cards.append(
        '<a class="card" href="#" data-g="%d">'
        '<div class="thumb"><div class="mesh" style="background:%s"></div>'
        '<div class="emo">%s</div><div class="shine"></div></div>'
        '<div class="play">▶</div>'
        '<div class="meta"><h3>%s</h3><p>%s</p>'
        '<div class="tags"><span class="tag lead">%s</span>%s</div></div></a>'
        % (i, mesh, g['emoji'], html.escape(g['title']), html.escape(g['blurb']),
           g['cat'], ''.join('<span class="tag">%s</span>' % html.escape(t) for t in g['tags'])))

shell = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Neon Arcade</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>&#127978;</text></svg>">
<style>
__HUBCSS__
/* ---- single-file shell ---- */
#player{position:fixed;inset:0;z-index:200;display:none;background:#05050b}
#player.on{display:flex;flex-direction:column}
#player iframe{flex:1;width:100%;border:0;background:#05050b}
#bar{display:flex;align-items:center;gap:14px;padding:10px 16px;
     background:linear-gradient(180deg,rgba(7,7,13,.97),rgba(7,7,13,.8));
     border-bottom:1px solid var(--line)}
#bar button{font:inherit;font-size:13.5px;font-weight:700;color:var(--txt);cursor:pointer;
     padding:9px 16px;border-radius:10px;border:1px solid var(--line);background:var(--card)}
#bar button:hover{background:rgba(255,255,255,.12)}
#bar b{font-size:15px}
</style>
</head>
<body>

<header class="top"><div class="top-in">
  <a class="brand" href="#"><span class="logo">&#127978;</span> NEON <span class="g">ARCADE</span></a>
  <div class="search"><span class="ic">&#128269;</span>
    <input id="search" type="text" placeholder="Search games&hellip;" autocomplete="off" spellcheck="false"></div>
  <div class="count" id="count"></div>
</div></header>

<div class="wrap">
  <section class="hero">
    <span class="kicker"><span class="dot"></span> One file &middot; no folders &middot; no internet</span>
    <h1>Sixteen games.<br>One single file.</h1>
    <p>Every game below is inside this one <code>.html</code> file &mdash; the code, the art, the sound.
    Copy it to a USB stick, email it, open it on any computer. It will work.</p>
    <div class="stats">
      <div class="stat"><b>__N__</b><i>Games</i></div>
      <div class="stat"><b>1</b><i>File</i></div>
      <div class="stat"><b>0</b><i>Network calls</i></div>
      <div class="stat"><b>&infin;</b><i>Retries</i></div>
    </div>
  </section>

  <div class="sec"><h2>The cabinet</h2><div class="ln"></div></div>
  <div class="grid" id="grid">
__CARDS__
  </div>

  <footer>
    One file, nothing else. Right-click &rarr; Save as &hellip; to keep a copy.<br>
    Scores save in this browser only. Press <kbd>Esc</kbd> to leave a game.
  </footer>
</div>

<div id="player">
  <div id="bar"><button id="back">&larr; All games</button><b id="now"></b></div>
  <iframe id="frame" title="game"></iframe>
</div>

__BLOCKS__

<script>
(function () {
  var grid = document.getElementById('grid');
  var player = document.getElementById('player');
  var frame = document.getElementById('frame');
  var now = document.getElementById('now');
  var search = document.getElementById('search');
  var count = document.getElementById('count');
  var cards = [].slice.call(grid.querySelectorAll('.card'));

  count.textContent = cards.length + ' games';
  cards.forEach(function (c, i) { c.style.animationDelay = (i * 30) + 'ms'; });

  function open(i, title) {
    var src = document.getElementById('g' + i);
    if (!src) return;
    frame.srcdoc = src.textContent;
    now.textContent = title;
    player.classList.add('on');
    document.body.style.overflow = 'hidden';
    setTimeout(function () { try { frame.contentWindow.focus(); } catch (e) {} }, 60);
  }
  function close() {
    player.classList.remove('on');
    frame.srcdoc = '';                 // stop the game's loop and audio
    document.body.style.overflow = '';
  }

  grid.addEventListener('click', function (e) {
    var card = e.target.closest('.card');
    if (!card) return;
    e.preventDefault();
    open(card.dataset.g, card.querySelector('h3').textContent);
  });
  document.getElementById('back').addEventListener('click', close);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && player.classList.contains('on')) close();
  });

  search.addEventListener('input', function () {
    var q = search.value.trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (c) {
      var hit = c.textContent.toLowerCase().indexOf(q) >= 0;
      c.style.display = hit ? '' : 'none';
      if (hit) shown++;
    });
    count.textContent = shown + ' / ' + cards.length + ' games';
  });
})();
</script>
</body>
</html>
"""

out = (shell
       .replace('__HUBCSS__', css_hub)
       .replace('__N__', str(len(cards)))
       .replace('__CARDS__', '\n'.join(cards))
       .replace('__BLOCKS__', '\n'.join(blocks)))

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(out)

print('games fused : %d' % len(cards))
print('output      : %s' % OUT)
print('size        : %.0f KB' % (len(out.encode('utf-8')) / 1024))
