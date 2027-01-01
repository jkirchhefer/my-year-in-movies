#!/usr/bin/env python3
"""Build the swipeable page: python3 -I build.py cards.json stats.json index.html   (card types: references/cards.md)"""
import datetime as dt, json, math, re, sys
from collections import Counter
from html import escape

def e(x): return escape(str(x))
LINKS = {}
def t(x):
    """Escape a title, linked if cards.json has a link for it. "Film, on 35mm" and "Film (1931)" match "Film"."""
    x = str(x); k = x if x in LINKS else next((k for k in sorted(LINKS, key=len, reverse=True) if x.startswith((k + ", ", k + " ("))), None)
    if not k: return e(x)
    return f'<a href="{e(LINKS[k])}">{e(k)}</a>{e(x[len(k):])}'

TXT = dict(months="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", days="Mon Tue Wed Thu Fri Sat Sun", back="Back", next="Next", again="Start over", more="More", theater="Theater day", home="Watched elsewhere", none="No movie", stars="stars", was="was", shot="Tap for a clean screenshot", noon="Noon", midnight="Midnight", clock24="")
def initials(): return [m[0].upper() for m in TXT["months"].split()]

PALETTES = dict(marquee="#b9152c #2536c9 #ffc93c #fff0c4 #24060d", midnight="#4a2386 #123a66 #ffab7a #f4ecff #120a24", rose="#a12a5a #5b2c72 #ffc7b5 #fff0ee #2d0a1c",
    forest="#1f5a3c #7a3d16 #f5c84c #f6f0dc #10231a", noir="#2e2e2e #5c1f1f #e8c872 #f3f0e8 #111111", ocean="#0b5563 #274690 #ffd166 #eef7f6 #06222b", candy="#b01f6b #0a6673 #ffdc5e #fff3f8 #2a0a24")
def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(w * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for w, x in zip((.2126, .7152, .0722), v))
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)

def num(x): return f"{x:g}" if isinstance(x, (int, float)) else str(x)

CSS = """
*{box-sizing:border-box;min-width:0}html,body{height:100%}@supports(height:100dvh){html,body{height:100dvh}}
body{margin:0;background:var(--ink);color:var(--pop);color-scheme:dark;font:16px/1.45 "Instrument Sans",system-ui,sans-serif;overflow:hidden}
h1,h2,h3,.big,.rank{font-family:"Big Shoulders Display",Impact,sans-serif;font-weight:900;line-height:1.05;margin:0;text-wrap:balance}
h2{font-size:clamp(32px,6vw,52px)}h3{font-size:clamp(20px,3vw,28px)}p{margin:0;max-width:62ch}.sm{font-size:14px}
#deck{height:calc(100% - 66px);display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none}#deck::-webkit-scrollbar{display:none}
section{flex:0 0 100%;height:100%;scroll-snap-align:start;scroll-snap-stop:always;overflow-y:auto;display:flex;padding:44px max(5vw,18px) 28px;background:var(--bg);color:var(--fg)}
.in{width:100%;max-width:860px;margin:auto;display:grid;gap:clamp(14px,2.6vh,26px)}
.a{--bg:var(--main);--fg:var(--pop);--hi:var(--accent);--dim:color-mix(in srgb,var(--main),white 25%)}.b{--bg:var(--pop);--fg:var(--ink);--hi:var(--main);--dim:color-mix(in srgb,var(--pop),var(--ink) 16%)}.c{--bg:var(--second);--fg:var(--pop);--hi:var(--accent);--dim:color-mix(in srgb,var(--second),white 25%)}
.facts{display:flex;flex-wrap:wrap;gap:14px 24px}.facts div{flex:1 1 92px}.facts.four{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}.facts.four div{text-align:center}@media(max-width:600px){.facts.four{grid-template-columns:repeat(2,minmax(0,1fr))}}.duo{display:grid;grid-template-columns:minmax(0,46vh) minmax(0,1fr);gap:clamp(18px,4vw,34px);align-items:center}.duo .photos{margin:0;max-width:none}@media(max-width:600px){.duo{grid-template-columns:1fr}}.facts .big{display:block;font-size:clamp(34px,6vw,52px);color:var(--hi)}
blockquote{margin:0;font-size:clamp(18px,2.6vw,23px);line-height:1.35}blockquote cite{display:block;font-style:normal;font-size:14px;opacity:.85;margin-top:4px}
#bar{position:fixed;inset:14px max(5vw,18px) auto;display:flex;gap:4px;z-index:2}#bar i{flex:1;height:4px;border-radius:2px;background:#0004}#bar i.on{background:#fff;box-shadow:0 0 0 1px #0005}
nav{height:66px;display:flex;justify-content:center;align-items:center;gap:12px;background:var(--ink)}
nav button{height:46px;padding:0 22px;border:0;border-radius:23px;background:var(--pop);color:var(--ink);font:600 16px "Instrument Sans",sans-serif;cursor:pointer}nav button:disabled{opacity:.35}button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
#cover{padding:0;position:relative;overflow:hidden}#cover svg{position:absolute;inset:0;width:100%;height:100%}
.sign{position:relative;width:min(88vw,680px);margin:auto;top:-9vh;background:var(--pop);color:var(--ink);text-align:center;padding:clamp(22px,5vw,44px) 20px;border:24px solid color-mix(in srgb,var(--main),black 45%);box-shadow:0 0 0 6px var(--main),0 26px 0 6px color-mix(in srgb,var(--main),black 35%)}
.bulbs{position:absolute;display:flex;justify-content:space-between;align-items:center;pointer-events:none}.bulbs i{flex:none;width:12px;height:12px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fff 0 12%,#ffe9a3 32%,var(--accent) 72%);box-shadow:0 0 9px 1px var(--accent);animation:blink 1.8s steps(1) infinite}.bulbs i:nth-child(even){animation-delay:-.9s}.bulbs.t{inset:-18px -18px auto}.bulbs.u{inset:auto -18px -18px}.bulbs.l{inset:10px auto 10px -18px;flex-direction:column}.bulbs.r{inset:10px -18px 10px auto;flex-direction:column}@keyframes blink{0%{opacity:1;filter:none}50%{opacity:1;filter:brightness(.8)}}@media(max-width:600px){.bulbs.t i:nth-child(8n+7),.bulbs.t i:nth-child(8n+8),.bulbs.u i:nth-child(8n+7),.bulbs.u i:nth-child(8n+8){display:none}}
.sign h1{font-size:clamp(44px,11vw,92px);line-height:.95}.sign p{margin:12px auto 0;font-weight:600;font-size:18px}
.cal{display:grid;gap:5px}.cal div{display:grid;grid-template-columns:34px repeat(31,minmax(0,1fr));gap:clamp(1px,.4vw,4px);align-items:center;font-size:13px}.cal i{aspect-ratio:1;max-height:20px;width:100%;border-radius:2px;background:var(--dim)}.cal .home{background:var(--hom)}.cal .theater{background:var(--thr)}.a{--thr:var(--accent);--hom:var(--second)}.b{--thr:var(--main);--hom:var(--second)}.c{--thr:var(--fg);--hom:var(--accent)}.cal .x{background:none}
.key{display:flex;flex-wrap:wrap;gap:6px 20px;font-size:15px}.key span::before{content:"";display:inline-block;width:13px;height:13px;border-radius:2px;margin-right:7px;background:var(--k)}
.rows{display:grid;gap:12px}.rows div{display:grid;gap:3px}.rows b{display:flex;justify-content:space-between;gap:12px}.rows i{display:block;height:20px;background:var(--hi);width:var(--w);border-radius:0 3px 3px 0}
.meter{display:grid;gap:7px}.meter div{display:grid;grid-template-columns:minmax(0,150px) minmax(0,1fr) 34px;gap:10px;align-items:center;font-size:15px;line-height:1.15}.meter i{height:clamp(18px,3.4vh,28px);width:var(--w);background:var(--hi);border-radius:0 3px 3px 0}
.clock{width:100%;height:auto;max-height:50vh;display:block}.clock text{font:13px "Instrument Sans",sans-serif;fill:var(--fg)}@media(max-width:600px){.clock text{font-size:18px}}
.seats{display:grid;gap:7px}.seats div{display:grid;grid-template-columns:26px repeat(var(--n),minmax(0,1fr));gap:clamp(3px,.8vw,8px);align-items:center;font-weight:600}.seats i{height:clamp(22px,4.2vh,36px);border-radius:8px 8px 4px 4px;background:var(--dim);display:grid;place-items:center;font-style:normal;font-size:14px}.seats .s{background:var(--hi);color:var(--bg)}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:18px 28px}.cols .big{font-size:clamp(48px,9vw,84px);color:var(--hi)}
.pairs{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:0 26px}.pairs li{display:flex;justify-content:space-between;gap:12px;padding:clamp(2px,.7vh,6px) 0;border-bottom:1px solid var(--dim)}.pairs b{color:var(--hi);text-align:right}
.hist{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:clamp(3px,1vw,8px);height:clamp(170px,32vh,290px);text-align:center;font-weight:600}.hist div{display:flex;flex-direction:column;justify-content:flex-end;height:100%}.hist i{flex:none;background:var(--fg);height:var(--h);min-height:3px;border-radius:3px 3px 0 0}.hist div:last-child i{background:var(--hi)}.hist span{font-size:14px}
.lists{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:22px 32px;align-items:end}.rank{margin:0;padding:0;list-style:none;display:grid;gap:2px}.rank li{display:grid;grid-template-columns:44px 1fr;align-items:baseline;font-size:clamp(20px,3.5vh,30px);line-height:1.12}.rank span:first-child{color:var(--hi)}a{color:inherit;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;text-decoration-color:color-mix(in srgb,currentColor,transparent 55%)}a:hover{text-decoration-color:currentColor}a:focus-visible{outline:3px solid var(--accent);outline-offset:2px}.chips a,.frames a,.tiles a{text-decoration:none}
.photos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(12px,2vw,18px);max-width:min(640px,58vh);width:100%;margin-inline:auto}.photos.three{max-width:min(640px,46vh)}.three figure:first-child{grid-column:1/-1}.photos.two{max-width:none}@media(max-width:600px){.photos.two{grid-template-columns:1fr}}.photos.wide{grid-template-columns:1fr;max-width:none}figure{margin:0;background:#fffaf0;color:#24060d;padding:8px 8px 10px;border-radius:3px;box-shadow:0 8px 20px #0006;transform:rotate(var(--t))}.wide figure{transform:none}figure img{display:block;width:100%;object-fit:cover;border-radius:2px}figcaption{padding-top:8px;font-size:14px;line-height:1.3}.aside{display:grid;grid-template-columns:minmax(0,1fr) minmax(96px,130px);gap:22px;align-items:center}.aside>div{display:grid;gap:16px}
.sets{display:grid;gap:clamp(14px,2.4vh,24px)}.sets h3{margin-bottom:10px}
.tiles{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px clamp(8px,1.6vw,16px)}.tiles svg{display:block;width:100%;height:auto;border-radius:4px;box-shadow:0 5px 14px #0005}.tiles li:first-child svg{outline:4px solid var(--hi)}.tiles b{display:block;margin-top:7px;font-size:14px;line-height:1.2}.tiles b span{color:var(--hi)}@media(max-width:600px){.tiles{grid-template-columns:repeat(3,minmax(0,1fr))}}.first li:first-child{font-size:clamp(34px,6.5vh,56px);line-height:1}
.vs{border-collapse:collapse;width:100%}.vs th,.vs td{text-align:right;padding:7px 0 7px 12px;border-bottom:1px solid var(--dim)}.vs th:first-child,.vs td:first-child{text-align:left;padding-left:0}.vs td:last-child{color:var(--hi);font-weight:600}
.stub{background:var(--pop);color:var(--ink);padding:clamp(20px,4vw,38px) clamp(26px,5vw,46px);display:grid;gap:18px;--hi:var(--main);-webkit-mask:radial-gradient(circle 11px at 0 50%,#0000 98%,#000) 0 0/51% 30px repeat-y,radial-gradient(circle 11px at 100% 50%,#0000 98%,#000) 100% 0/51% 30px repeat-y;mask:radial-gradient(circle 11px at 0 50%,#0000 98%,#000) 0 0/51% 30px repeat-y,radial-gradient(circle 11px at 100% 50%,#0000 98%,#000) 100% 0/51% 30px repeat-y}
.spread{display:grid;gap:clamp(18px,3vh,30px)}.spread .head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:6px}.spread .plot{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:clamp(3px,.8vw,8px);align-items:end}.spread .plot div{display:grid;gap:5px;text-align:center;font-size:13px}.spread .plot p{display:flex;flex-wrap:wrap-reverse;justify-content:center;gap:3px;max-width:none}.spread .plot i{width:clamp(7px,1.5vw,12px);aspect-ratio:1;border-radius:50%;background:var(--dim)}.spread .plot i.s{background:var(--hi);box-shadow:0 0 10px var(--hi)}.spread .plot span{border-top:2px solid var(--dim);padding-top:3px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.chips span{border:1.5px solid var(--hi);border-radius:99px;padding:3px 11px;font-size:14px}.chips .top{background:var(--hi);color:var(--bg);font-weight:600}
.shift{display:grid;gap:clamp(4px,1vh,9px)}.shift div{display:grid;grid-template-columns:minmax(0,170px) minmax(0,1fr) 34px;gap:12px;align-items:center;font-size:15px;line-height:1.15}.shift .track{position:relative;height:18px;background:linear-gradient(var(--dim),var(--dim)) 0 50%/100% 2px no-repeat}.shift .track *{position:absolute;top:50%}.shift u{left:var(--l);width:var(--w);height:6px;margin-top:-3px;background:linear-gradient(90deg,transparent,var(--hi))}.shift .dn u{background:linear-gradient(270deg,transparent,var(--fg))}.shift s{left:var(--a);width:12px;height:12px;margin:-6px;border-radius:50%;border:2px solid var(--fg);background:var(--bg)}.shift em{left:var(--b);width:18px;height:18px;margin:-9px;border-radius:50%;background:var(--hi)}.shift .dn em{background:var(--fg)}.shift b{text-align:right}
.months{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:clamp(3px,1vw,10px);height:clamp(150px,27vh,240px);text-align:center;font-size:13px}.months div{display:grid;grid-template:minmax(0,1fr) auto/1fr 1fr;align-items:end;gap:4px 2px;height:100%}.months i{height:max(2px,var(--h));background:var(--dim);border-radius:2px 2px 0 0}.months i+i{background:var(--hi)}.months span{grid-column:1/-1}
.crowd{display:grid;grid-template-columns:repeat(auto-fill,minmax(clamp(27px,3.8vw,36px),1fr));gap:clamp(4px,.8vw,7px)}.crowd svg{display:block;width:100%;height:auto;color:var(--hi)}.crowd .s{color:var(--fg)}
.frames{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(clamp(98px,17vw,136px),1fr));background:var(--ink);border-radius:4px;overflow:hidden}.frames li{padding:17px 5px;background:repeating-linear-gradient(90deg,var(--pop) 0 9px,transparent 9px 18px) 4px 5px/100% 7px no-repeat,repeating-linear-gradient(90deg,var(--pop) 0 9px,transparent 9px 18px) 4px calc(100% - 5px)/100% 7px no-repeat}.frames div{height:100%;min-height:58px;background:var(--accent);color:var(--ink);border-radius:3px;padding:6px 8px;display:flex;flex-direction:column;justify-content:space-between;font-size:13px;line-height:1.15;font-weight:600}.frames .hot div{background:var(--main);color:var(--pop)}.frames small{font-size:13px;font-weight:400}
.cans{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));grid-auto-flow:column;gap:clamp(10px,3vw,30px);align-items:end}.cans .pile{display:flex;flex-direction:column;gap:3px;margin-bottom:10px}.cans .pile i{height:clamp(9px,1.9vh,15px);border-radius:4px;background:linear-gradient(90deg,var(--dim),var(--fg) 30%,var(--dim));border-bottom:2px solid var(--ink)}.cans .win .pile i{background:linear-gradient(90deg,var(--dim),var(--hi) 30%,var(--dim))}.cans .big{font-size:clamp(34px,7vw,60px);color:var(--hi)}.cans p{font-size:14px}
.stars{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:clamp(14px,3vh,30px) 40px}.stars div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 14px;align-items:end}.stars svg{grid-column:1/-1;width:100%;max-width:290px;height:auto}.stars b{font-size:20px}
.deltas{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:16px 20px}.deltas .big{display:flex;align-items:center;gap:9px;font-size:clamp(36px,6vw,52px);color:var(--k)}.deltas svg{flex:none;width:.66em;height:.66em}.deltas .up{--k:var(--main)}.deltas .down{--k:var(--second)}.deltas .swap{--k:var(--fg)}.a .deltas>div,.c .deltas>div{--k:var(--hi)}.deltas p{line-height:1.3}.deltas small{display:block;font-size:14px;opacity:.8;margin-top:2px}
.stacked{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:clamp(4px,1.3vw,12px);height:clamp(190px,36vh,330px);text-align:center;font-size:13px}.stacked div{display:flex;flex-direction:column;justify-content:flex-end;height:100%}.stacked b{font-size:clamp(13px,2.4vw,18px);margin-bottom:3px}.stacked i{height:calc(var(--h)*.82);background:var(--hi)}.stacked i:first-of-type{background:var(--fg);border-radius:3px 3px 0 0}.stacked span{margin-top:5px}
.countup{list-style:none;margin:0;padding:0;display:grid}.countup li{display:grid;grid-template-columns:clamp(58px,11vw,84px) minmax(0,1fr) auto;gap:2px 16px;align-items:center;padding:clamp(8px,1.4vh,13px) 0;border-top:1px solid color-mix(in srgb,currentColor,transparent 72%)}.countup .n{font:900 clamp(30px,6vw,46px)/1 "Big Shoulders Display",Impact,sans-serif;grid-row:span 2}.countup h3{align-self:end}.countup p{grid-column:2/-1;font-size:15px;line-height:1.3}.countup .hit{background:var(--accent);color:var(--ink);border-radius:6px;border-color:transparent;padding-inline:12px;margin-inline:-12px}.countup .hit .n{font-size:clamp(33px,6.6vw,50px)}.countup .st{letter-spacing:.02em;font-weight:600;white-space:nowrap}
.line{list-style:none;margin:0;padding:0 0 0 34px;display:grid;gap:clamp(7px,1.5vh,15px);position:relative}.line::before{content:"";position:absolute;left:8px;top:8px;bottom:8px;width:6px;border-radius:3px;background:linear-gradient(var(--accent),var(--main) 55%,var(--second))}.line li{position:relative}.line li::before{content:"";position:absolute;left:-34px;top:3px;width:22px;height:22px;border-radius:50%;background:var(--accent);border:4px solid var(--main)}.line h3{font-size:clamp(20px,3.1vh,28px)}.line small{display:block;font-size:14px;line-height:1.2}.line p{font-size:15px;line-height:1.3}
section{position:relative}.in{position:relative;z-index:1}.withart{display:grid;grid-template-columns:minmax(0,1fr) clamp(78px,14vw,124px);gap:20px;align-items:center}.withart.low{grid-template-columns:minmax(0,1fr) clamp(62px,9vw,84px)}.withart>div{display:grid;gap:clamp(10px,2vh,18px)}.withart svg{display:block;width:100%;height:auto}.withart .tile{border-radius:5px;box-shadow:0 7px 18px #0006;transform:rotate(2.5deg)}
.five{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));justify-items:center}.five svg{width:min(100%,clamp(48px,11vh,96px));height:auto;filter:drop-shadow(0 0 12px color-mix(in srgb,var(--accent),transparent 45%))}
.night{--hi:var(--main);--dim:#d8b99a}.decor{position:absolute;left:0;width:100%;pointer-events:none}.drips{top:0;height:clamp(90px,17vh,150px)}.night .in{padding-top:clamp(14px,4vh,40px)}.night .spread .plot i{width:clamp(9px,2vw,17px)}.night .spread .plot i.s{width:clamp(13px,2.5vw,20px);aspect-ratio:1.55;border-radius:75% 12%;transform:rotate(18deg);background:radial-gradient(circle,var(--ink) 0 19%,var(--accent) 21% 40%,transparent 43%),var(--main);box-shadow:none}.night .spread .plot p{gap:5px}
.fire{--bg:var(--ink);--fg:var(--pop);--hi:var(--accent);background:linear-gradient(var(--ink) 15%,#5e0b16 70%,var(--main))}.flames{bottom:0;height:46vh}.flames path{transform-origin:50% 100%;animation:lick 1.9s ease-in-out infinite alternate}.flames path:nth-child(2){animation-duration:1.4s}.flames path:nth-child(3){animation-duration:1.1s}@keyframes lick{to{transform:scaleY(1.09)}}
.fire .bubbles blockquote{background:var(--pop);color:var(--ink);box-shadow:0 6px 18px #0007}.fire .bubbles blockquote::after{border-top-color:var(--pop)!important}.fire .bubbles blockquote:nth-child(even){background:var(--accent);color:var(--ink)}.fire .bubbles blockquote:nth-child(even)::after{border-top-color:var(--accent)!important}
.leaders{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,3vw,28px)}.leaders>div{display:grid;gap:10px;align-content:start}.leaders svg{display:block;width:100%;height:auto;border-radius:6px}.leaders text{font:900 66px "Big Shoulders Display",Impact,sans-serif;fill:var(--ink)}.reel{display:flex;gap:3px;background:var(--ink);padding:9px 4px;border-radius:3px;background-image:repeating-linear-gradient(90deg,var(--pop) 0 5px,transparent 5px 11px),repeating-linear-gradient(90deg,var(--pop) 0 5px,transparent 5px 11px);background-size:100% 3px;background-position:3px 3px,3px calc(100% - 3px);background-repeat:no-repeat}.reel i{flex:1;max-width:26px;height:clamp(40px,8vh,64px);background:linear-gradient(0deg,var(--fg) var(--h),color-mix(in srgb,var(--second),var(--ink) 35%) var(--h))}.reel .s{background:linear-gradient(0deg,var(--accent) var(--h),color-mix(in srgb,var(--second),var(--ink) 35%) var(--h))}@media(max-width:600px){.leaders{grid-template-columns:1fr}.leaders>div{grid-template-columns:92px minmax(0,1fr);gap:4px 14px}.leaders svg{grid-row:1/4}.reel i{height:34px}}
.screens .big{display:grid;place-items:center;aspect-ratio:var(--r);height:clamp(84px,15vh,132px);background:linear-gradient(160deg,var(--pop),color-mix(in srgb,var(--pop),var(--accent) 45%));color:var(--ink);border-radius:3px;box-shadow:0 0 34px color-mix(in srgb,var(--pop),transparent 45%);margin-bottom:16px;max-width:100%}.screens{align-items:start}
.bubbles{display:grid;gap:clamp(12px,2.2vh,20px)}.bubbles blockquote{position:relative;width:fit-content;max-width:88%;background:var(--hi);color:var(--bg);border-radius:20px;padding:11px 18px;font-size:clamp(17px,2.4vw,21px)}.bubbles blockquote:nth-child(even){justify-self:end;background:var(--second);color:var(--pop)}.bubbles blockquote::after{content:"";position:absolute;bottom:-9px;left:24px;border:10px solid transparent;border-top-color:var(--hi);border-bottom:0;border-left:0}.bubbles blockquote:nth-child(even)::after{left:auto;right:24px;border:10px solid transparent;border-top-color:var(--second);border-bottom:0;border-right:0}
.c .bubbles blockquote{color:var(--ink)}.c .bubbles blockquote:nth-child(even){background:var(--pop);color:var(--ink)}.c .bubbles blockquote:nth-child(even)::after{border-top-color:var(--pop)}
.board{background:var(--pop);color:var(--ink);position:relative;border:24px solid var(--ink);border-radius:4px;padding:6px 18px}.board blockquote{font-family:"Big Shoulders Display",Impact,sans-serif;font-weight:800;font-size:clamp(21px,3.7vw,31px);line-height:1.08;padding:clamp(8px,1.5vh,13px) 0;border-bottom:2px solid color-mix(in srgb,var(--ink),transparent 75%)}.board blockquote:last-child{border:0}.board cite{font:14px "Instrument Sans",sans-serif}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
.float{inset:0;height:100%}.space{--bg:var(--ink);--fg:var(--pop);--hi:var(--accent);--dim:color-mix(in srgb,var(--ink),white 25%)}
.credits{list-style:none;margin:0;padding:0;columns:3 170px;column-gap:26px;text-align:center;font-weight:600;font-size:15px;line-height:1.3}.credits li{break-inside:avoid;padding:4px 0}.credits a{text-decoration:none}
.hint{justify-self:center;border:0;background:none;color:inherit;font:600 14px "Instrument Sans",sans-serif;padding:8px 14px;cursor:pointer;opacity:.85}.share .stub{cursor:pointer}.shot #bar,.shot nav,.shot .hint{display:none}body.shot #deck{height:100%}
.items span{display:block}
nav{position:relative}#more{position:absolute;right:max(3vw,10px);background:var(--accent);color:var(--ink);padding:0 13px;display:flex;align-items:center;gap:6px;font-size:15px}#more[hidden]{display:none}#more svg{width:12px;height:12px}
@media(max-width:600px){#deck{height:calc(100% - 58px - env(safe-area-inset-bottom))}nav{height:calc(58px + env(safe-area-inset-bottom));padding-bottom:env(safe-area-inset-bottom)}nav button{height:44px}
section{padding:34px 18px 20px}.in{gap:clamp(12px,2vh,18px)}h2{font-size:clamp(29px,8.2vw,36px);line-height:1}.facts{gap:12px 16px}.facts .big,.deltas .big{font-size:clamp(30px,8.6vw,38px)}.facts:not(.four){display:grid;grid-template-columns:repeat(auto-fit,minmax(88px,1fr));font-size:15px;line-height:1.3}
.cols.screens{gap:16px}.cols.screens>div{display:grid;grid-template-columns:88px minmax(0,1fr);gap:2px 14px;align-items:start}.cols.screens .big{grid-row:1/3;width:88px;height:auto;font-size:34px;margin:3px 0 0}.cols.screens .items{font-size:15px;line-height:1.4}.cols.screens .items span{display:inline}.cols.screens .items span:not(:last-child)::after{content:", "}
.crowd{gap:4px}.crowd+.cols{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.crowd+.cols .big{font-size:42px}.crowd+.cols h3{font-size:18px}.crowd+.cols p{font-size:14px;line-height:1.3}
.frames li{padding:13px 4px;background-position:4px 3px,4px calc(100% - 3px)}.frames div{min-height:46px;padding:5px 7px}
.sets .tiles:has(>li:nth-child(5):last-child){grid-template-columns:2.15fr 1fr 1fr;gap:10px}.sets .tiles:has(>li:nth-child(5):last-child) li:first-child{grid-row:span 2}.sets .tiles b{font-size:13px;margin-top:5px}.sets h3{margin-bottom:8px}
.stars{gap:10px}.stars div{grid-template-columns:minmax(0,1fr) 150px 44px;align-items:center}.stars svg{grid-column:2;grid-row:1}.stars b{font-size:17px}.stars b:nth-child(2){grid-column:3;text-align:right}
.withart{gap:14px;grid-template-columns:minmax(0,1fr) 76px}.five svg{width:min(100%,46px)}.hist{height:clamp(150px,27vh,230px)}.stacked{height:clamp(170px,30vh,260px)}.photos.two figure:nth-child(n){transform:none}.share{padding:28px 16px 8px}.share .in{gap:6px}.share .stub{padding:18px 26px;gap:12px;font-size:15px;line-height:1.38}.share .facts{gap:8px 14px}.share .facts .big{font-size:32px}.share .sm{font-size:13px;line-height:1.35}}@media(max-width:600px) and (max-height:600px){.share .stub{padding:12px 24px;gap:8px;font-size:14px}.share .facts .big{font-size:26px}.share h2{font-size:26px}}
@media(max-height:480px) and (min-width:601px){#deck{height:calc(100% - 50px)}nav{height:50px}nav button{height:38px}section{padding:32px max(6vw,env(safe-area-inset-left)) 18px}h2{font-size:30px}.sign{top:-2vh;padding:14px 20px}.sign h1{font-size:46px}.photos:not(.wide){max-width:640px}.hist,.stacked,.months{height:190px}.duo{grid-template-columns:1fr 1fr}.clock{max-height:none}}
@media(max-width:350px){body{font-size:15px}.cal div{grid-template-columns:28px repeat(31,minmax(0,1fr))}}
"""
ROOM = '<svg viewBox="0 0 400 700" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><path fill="var(--second)" d="M-900-400h2200v1100H-900z"/><path fill="var(--ink)" opacity=".28" d="M-900 560h2200v140H-900z"/><ellipse cx="200" cy="640" rx="330" ry="38" fill="var(--main)"/><path fill="var(--accent)" opacity=".3" d="M330 400h60l60 190H270z"/><path fill="var(--accent)" d="M336 372h48l16 44h-80z"/><path fill="var(--ink)" d="M357 416h6v190h-6zM338 604h44v8h-44z"/><path fill="var(--main)" d="M90 500q0-34 36-34h148q36 0 36 34v70H90z"/><path fill="color-mix(in srgb,var(--main),black 28%)" d="M62 540q0-22 22-22t22 22v24h188v-24q0-22 22-22t22 22v72H62z"/><path fill="color-mix(in srgb,var(--main),white 12%)" d="M106 548h93v26h-93zM201 548h93v26h-93z"/><path fill="var(--ink)" d="M76 612h12v16H76zM312 612h12v16h-12z"/><path fill="var(--pop)" d="M176 520h48l-7 34h-34z"/><path fill="var(--main)" d="M184 520h8l3 34h-7zM208 520h8l-4 34h-7z"/><g fill="var(--accent)"><circle cx="184" cy="517" r="8"/><circle cx="196" cy="512" r="9"/><circle cx="209" cy="513" r="8"/><circle cx="217" cy="518" r="7"/></g></svg>'
STREET = """<svg viewBox="0 0 800 800" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><path fill="var(--second)" d="M-800 0h2400v800h-2400z"/><path fill="var(--ink)" opacity=".35" d="M-800 380h560v-60h120v60h180V260h680v120h180v-50h140v50h540v420h-2400z"/>
<path fill="var(--main)" d="M90 150h620v560H90z"/><path fill="var(--ink)" opacity=".22" d="M90 150h620v560H90z"/><path fill="var(--ink)" opacity=".25" d="M560 150h150v560H560z"/><path fill="var(--main)" d="M70 130h660v34H70z"/>
<path fill="var(--accent)" d="M130 520h170v190H130zM500 520h170v190H500z"/><path fill="var(--ink)" d="M212 520h6v190h-6zM582 520h6v190h-6z"/><path fill="var(--main)" d="M325 530h150v180H325z"/><path fill="var(--pop)" d="M345 550h110v80H345z"/><circle cx="400" cy="596" r="17" fill="var(--ink)"/><path fill="var(--ink)" d="M368 630q32-34 64 0z"/><path fill="var(--ink)" opacity=".3" d="M325 640h150v12H325z"/>
<path fill="var(--ink)" d="M-800 710h2400v90h-2400z"/><path fill="var(--accent)" opacity=".28" d="M130 710h170l50 90H70zM500 710h170l60 90H450z"/></svg>"""

def bulbs(n, m): return "".join(f'<span class="bulbs {k}" aria-hidden="true">{"<i></i>" * (n if k in "tu" else m)}</span>' for k in "tulr")
def facts(x): return f'<div class="facts{" four" if len(x) == 4 else ""}">' + "".join(f'<div><span class="big">{e(num(a))}</span>{e(b)}</div>' for a, b in x) + "</div>"
ARROWS = dict(up=("Up", "M10 1l8 9h-5v9H7v-9H2z"), down=("Down", "M10 19l8-9h-5V1H7v9H2z"), swap=("Changed", "M13 1l6 5-6 5V8H2V4h11zM7 9v3h11v4H7v3l-6-5z"))
def deltas(x):
    out = ""
    for d in x:
        if d["dir"] not in ARROWS: raise SystemExit(f"change {d['label']!r}: dir must be up, down or swap")
        word, path = ARROWS[d["dir"]]
        out += f'<div class="{d["dir"]}"><span class="big"><svg viewBox="0 0 20 20" role="img" aria-label="{word}"><path fill="currentColor" d="{path}"/></svg>{e(num(d["now"]))}</span><p>{e(d["label"])}<small>{e(TXT["was"])} {e(d["was"])}</small></p></div>'
    return f'<div class="deltas">{out}</div>'
def ol(items, cls=""): return f'<ol class="rank {cls}">' + "".join(f"<li><span>{i}</span><span class=\"n\">{t(x)}</span></li>" for i, x in enumerate(items, 1)) + "</ol>"

def calendar(c, S):
    rows, Y = "", S["year"]
    for m in range(1, 13):
        n = (dt.date(Y + m // 12, m % 12 + 1, 1) - dt.timedelta(1)).day
        rows += f"<div>{e(TXT["months"].split()[m - 1])}" + "".join(f'<i class="{"x" if d > n else S["calendar"].get("%d-%02d-%02d" % (Y, m, d), "")}"></i>' for d in range(1, 32)) + "</div>"
    kinds = set(S["calendar"].values())
    key = "".join(f'<span style="--k:var(--{v})">{t}</span>' for k, v, t in (("theater", "thr", TXT["theater"]), ("home", "hom", c.get("home_label", TXT["home"])), ) if k in kinds)
    return f'<div class="cal" role="img" aria-label="Calendar of movie days">{rows}</div><div class="key">{key}<span style="--k:var(--dim)">{e(TXT["none"])}</span></div>'

def bars(c, S):
    rows = c.get("rows") or S["theater"]["by_theater"]; top = max(v for _, v in rows)
    return '<div class="rows">' + "".join(f'<div><b><span>{e(n)}</span><span>{e(num(v))}</span></b><i style="--w:{v / top * 100:.1f}%"></i></div>' for n, v in rows) + "</div>"

def meter(c, S):
    top = c.get("max") or max(v for _, v in c["rows"])
    return '<div class="meter">' + "".join(f'<div><span>{t(n)}</span><i style="--w:{v / top * 100:.1f}%"></i><b>{e(num(v))}</b></div>' for n, v in c["rows"]) + "</div>"

def clock(c, S):
    pts = S["theater"]["showtimes"]; lo = math.floor(min(t for _, t in pts)); hi = max(23.5, max(t for _, t in pts) + .4); W, H, L = 520, 390, 46
    x = lambda t: L + (t - lo) / (hi - lo) * (W - L - 12); y = lambda d: 52 + d * 48
    label = lambda h: f"{h % 24}:00" if TXT["clock24"] else TXT["noon"] if h == 12 else TXT["midnight"] if h == 24 else f"{h % 12 or 12}{'am' if h % 24 < 12 else 'pm'}"
    out = "".join(f'<text x="{x(h):.0f}" y="16" text-anchor="{"start" if h == lo else "middle"}">{label(h)}</text><path d="M{x(h):.0f} 24V{H}" stroke="var(--dim)"/>' for h in range(lo, int(hi) + 1, 2))
    out += "".join(f'<text x="0" y="{y(i) + 5}">{d}</text>' for i, d in enumerate(TXT["days"].split()))
    peak = Counter(d for d, _ in pts).most_common(1)[0][0]; bins = Counter((d, round(t * 2)) for d, t in pts); seen = Counter()
    for d, t in sorted(pts):
        k = (d, round(t * 2)); n = seen[k]; seen[k] += 1; w = math.ceil(bins[k] / 4); r = math.ceil(bins[k] / w)
        out += f'<circle cx="{x(t) + (n % w - (w - 1) / 2) * 10:.1f}" cy="{y(d) + (n // w - (r - 1) / 2) * 10:.1f}" r="4.6" fill="var(--{"hi" if d == peak else "fg"})"/>'
    return f'<svg class="clock" viewBox="0 0 {W} {H}" role="img" aria-label="Showtimes by weekday and hour">{out}</svg>'

def seats(c, S):
    n = c.get("seats_across", 10); got = {}
    for s, k in S["theater"]["seats"]:
        m = re.fullmatch(r"([A-Za-z]{1,2})-?(\d+)", s)
        if m and int(m[2]) <= n: got[(m[1].upper(), int(m[2]))] = k
    return f'<div class="seats" style="--n:{n}">' + "".join(f"<div>{r}" + "".join(f'<i class="{"s" if (r, i) in got else ""}">{got.get((r, i), "")}</i>' for i in range(1, n + 1)) + "</div>" for r in sorted({r for r, _ in got})) + "</div>"

def histogram(c, S):
    h = {float(k): v for k, v in S["diary"]["histogram"]}; top = max(h.values())
    star = f'<svg viewBox="0 0 20 19" aria-hidden="true"><path fill="var(--accent)" d="{STAR}"/></svg>'
    five = f'<div class="five">{star * int(c["big_stars"])}</div>' if c.get("big_stars") else ""
    return five + '<div class="hist" role="img" aria-label="Watches at each star rating">' + "".join(f'<div>{h.get(s / 2, 0)}<i style="--h:{h.get(s / 2, 0) / top * 78:.1f}%"></i><span>{s / 2:g}</span></div>' for s in range(1, 11)) + "</div>"

def mark(v, cut): return "s" if v >= cut else "n"

def dots(row):
    got = {float(k): v for k, v in dict(row["ratings"]).items()}; cut = row["from"]
    plot = "".join(f'<div><p>{f"<i class={mark(s / 2, cut)}></i>" * got.get(s / 2, 0)}</p><span>{s / 2:g}</span></div>' for s in range(1, 11))
    chips = "".join(f'<span class="{"top" if x in row.get("top", []) else ""}">{t(x)}</span>' for x in row["standouts"])
    return f'<div><div class="head"><h3>{e(row["label"])}</h3><span>{e(row.get("aside", ""))}</span></div><div class="plot" role="img" aria-label="{e(row["label"])} films by star rating">{plot}</div><div class="chips">{chips}</div></div>'

def shift_rows(c, S):
    top = c.get("max", 5); out = ""
    for name, a, b in c.get("rows") or S["changed_ratings"]:
        out += f'<div class="{"dn" if b < a else ""}"><span>{t(name)}</span><span class="track" style="--l:{min(a, b) / top * 100:g}%;--w:{abs(b - a) / top * 100:g}%;--a:{a / top * 100:g}%;--b:{b / top * 100:g}%"><u></u><s></s><em></em></span><b>{b:g}</b></div>'
    return f'<div class="shift">{out}</div>'

def months(c, S):
    a, b = c.get("before") or S["last_year"]["by_month"], c.get("after") or S["diary"]["by_month"]; top = max(a + b)
    y = S["year"]
    return '<div class="months" role="img" aria-label="Watches by month, this year and last">' + "".join(f'<div><i style="--h:{p / top * 100:.1f}%"></i><i style="--h:{q / top * 100:.1f}%"></i><span>{m}</span></div>' for m, p, q in zip(initials(), a, b)) + f'</div><div class="key"><span style="--k:var(--dim)">{y - 1}</span><span style="--k:var(--hi)">{y}</span></div>'

def stacked(c, S):
    top = max(b for _, _, b in c["rows"]); a, b = c["labels"]
    if any(x > y for _, x, y in c["rows"]): raise SystemExit("stacked: a part is larger than its total")
    return f'<div class="stacked" role="img" aria-label="{e(", ".join(f"{m} {x} of {y}" for m, x, y in c["rows"]))}">' + "".join(f'<div><b>{y}</b><i style="--h:{(y - x) / top * 100:.1f}%"></i><i style="--h:{x / top * 100:.1f}%"></i><span>{m}</span></div>' for m, x, y in c["rows"]) + f'</div><div class="key"><span style="--k:var(--hi)">{e(a)}</span><span style="--k:var(--fg)">{e(b)}</span></div>'

def countup(c, S):
    return '<ol class="countup">' + "".join(f'<li class="{"hit" if x.get("hit") else ""}"><span class="n">{x["n"]}</span><h3>{t(x["title"])}</h3><span class="st">{f"""{x["rating"]:g} {e(TXT["stars"])}""" if x.get("rating") else ""}</span><p>{"“" + e(x["quote"]) + "”" if x.get("quote") else ""}</p></li>' for x in c["rows"]) + "</ol>"

def timeline(c, S):
    return '<ol class="line">' + "".join(f'<li><small>{e(x["when"])}</small><h3>{t(x["title"])}</h3>' + (f'<p>“{e(x["quote"])}”</p>' if x.get("quote") else "") + "</li>" for x in c["rows"]) + "</ol>"

STAR = "M10 1l2.7 5.8 6.3.8-4.6 4.4 1.2 6.3L10 15.200l-5.600 3.100 1.200-6.300L1 7.600l6.300-.8z"
def stars(c, S):
    out = ""
    for i, (n, v) in enumerate(c["rows"]):
        row = "".join(f'<path d="{STAR}" transform="translate({k * 21} 0)"/>' for k in range(5))
        w = math.floor(v) * 21 + 1 + (v % 1) * 18
        out += f'<div><b>{e(n)}</b><b>{v:g}</b><svg viewBox="0 0 105 20" role="img" aria-label="{v:g} of 5 stars"><clipPath id="s{i}"><path d="M0 0h{w:.2f}v20H0z"/></clipPath><g fill="var(--dim)">{row}</g><g fill="var(--hi)" clip-path="url(#s{i})">{row}</g></svg></div>'
    return f'<div class="stars">{out}</div>'


TICKET = '<svg style="display:none"><symbol id="tk" viewBox="0 0 46 24"><path fill="currentColor" d="M3 0h27a2.500 2.500 0 0 0 5 0h8a3 3 0 0 0 3 3v18a3 3 0 0 0-3 3h-8a2.500 2.500 0 0 0-5 0H3a3 3 0 0 0-3-3V3a3 3 0 0 0 3-3z"/><g fill="none" stroke="var(--ink)"><path d="M32.500 4.500v15" stroke-width="1.200" stroke-dasharray="2 1.700"/><path d="M5 4h22v16H5z" stroke-width="1" opacity=".55"/></g><path fill="var(--ink)" d="M16 6.500l1.600 3.500 3.800.4-2.800 2.600.8 3.800-3.400-1.900-3.400 1.900.8-3.800-2.800-2.600 3.800-.4z"/><path stroke="var(--ink)" stroke-width="1.300" d="M37 7h5M37 10h5M37 13h5M37 16h5"/></symbol></svg>'
def leaders(c, S):
    out = ""
    for x in c["columns"]:
        a = min(x["average"] / 5, .9999) * 2 * math.pi; px, py = 100 + 150 * math.sin(a), 70 - 150 * math.cos(a)
        dial = f'<svg viewBox="0 0 200 140" role="img" aria-label="{x["average"]:g} average"><path fill="var(--pop)" d="M0 0h200v140H0z"/><path fill="var({"--accent" if x is max(c["columns"], key=lambda y: y["average"]) else "--dim"})" d="M100 70V-80A150 150 0 {int(a > math.pi)} 1 {px:.1f} {py:.1f}z"/><g fill="none" stroke="var(--ink)" stroke-width="2"><path d="M0 70h200M100 0v140" opacity=".5"/><circle cx="100" cy="70" r="60"/><circle cx="100" cy="70" r="53"/></g><text x="100" y="94" text-anchor="middle">{x["average"]:.2f}</text></svg>'
        strip = "".join(f'<i class="{"s" if x.get("best") and i == 0 else ""}" style="--h:{v / 5 * 100:g}%"></i>' for i, v in enumerate(x["ratings"]))
        out += f'<div>{dial}<h3>{e(x["heading"])}</h3><div class="reel" role="img" aria-label="Ratings: {", ".join(f"{v:g}" for v in x["ratings"])}">{strip}</div><p class="sm">{e(x.get("text", ""))}</p></div>'
    return f'<div class="leaders">{out}</div>'

def scatter(n, one): return '<svg class="decor float" viewBox="0 0 800 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' + "".join(one(i, (i * 197 + 31) % 800, (i * 283 + 17) % 600, .5 + (i * 7 % 10) / 10) for i in range(n)) + "</svg>"
HEART = "M0 8C-14-3-7-14 0-6 7-14 14-3 0 8z"
SNOW = scatter(70, lambda i, x, y, k: f'<circle cx="{x}" cy="{y}" r="{k * 4:.1f}" fill="var(--fg)" opacity="{.14 + k / 8:.2f}"/>')
HEARTS = scatter(34, lambda i, x, y, k: f'<path d="{HEART}" transform="translate({x} {y}) rotate({i * 23 % 50 - 25}) scale({k:.1f})" fill="var(--hi)" opacity=".26"/>')
SPACE = scatter(90, lambda i, x, y, k: f'<circle cx="{x}" cy="{y}" r="{k * 1.7:.1f}" fill="var(--{"hi" if i % 5 == 0 else "fg"})" opacity="{.3 + k / 4:.2f}"/>')
CONFETTI = scatter(60, lambda i, x, y, k: f'<path d="M-6-3h12v6h-12z" transform="translate({x} {y}) rotate({i * 47 % 180}) scale({k:.1f})" fill="var(--{("hi", "fg", "dim")[i % 3]})" opacity=".4"/>')
DRIPS = '<svg class="decor drips" viewBox="0 0 800 130" preserveAspectRatio="none" aria-hidden="true"><path fill="#b9152c" d="M0 0h800v22q-8 0-9 14v58q-1 13-10 13t-10-13V44q-1-12-10-12t-10 12v18q-1 9-8 9t-8-9V40q-1-14-14-14h-34q-10 0-11 14v70q-1 14-11 14t-11-14V46q-1-13-10-13t-10 13v32q-1 9-8 9t-8-9V38q-1-13-13-13H430q-9 0-10 11v20q-1 9-8 9t-8-9V36q-1-11-11-11H214q-9 0-10 10v10q-1 8-7 8t-7-8V34q-1-10-10-10H62q-9 0-10 10v30q-1 9-8 9t-8-9V34q-1-12-10-12H0z"/></svg>'
def flame(n, h, seed, color):
    w = 800 / n; d = "M0 300"
    for i in range(n):
        x, k = i * w, h * (.62 + .38 * abs(math.sin(i * 2.3 + seed)))
        d += f"C{x + .02 * w:.0f} {300 - .35 * k:.0f} {x + .62 * w:.0f} {300 - .5 * k:.0f} {x + .42 * w:.0f} {300 - k:.0f}C{x + .85 * w:.0f} {300 - .78 * k:.0f} {x + 1.05 * w:.0f} {300 - .4 * k:.0f} {x + w:.0f} {300 - .16 * h:.0f}"
    return f'<path fill="{color}" d="{d}V300z"/>'
FLAMES = '<svg class="decor flames" viewBox="0 0 800 300" preserveAspectRatio="none" aria-hidden="true">' + flame(7, 285, .4, "#d3261f") + flame(9, 205, 1.9, "#f47a20") + flame(11, 120, 3.1, "#ffc93c") + "</svg>"

def big(x): return f'<div class="big" style="--r:{float(x.get("ratio", 1.85))}">{e(num(x["big"]))}</div>' if "big" in x else ""

def columns(c, S):
    cls = "cols screens" if c.get("style") == "screens" else "cols"
    item = lambda i: f"<span>{t(i)}</span>"
    return f'<div class="{cls}">' + "".join(f'<div>{big(x)}<h3>{e(x.get("heading", ""))}</h3><p class="items">{"".join(map(item, x.get("items", [])))}</p></div>' for x in c["columns"]) + "</div>"

def tiles(c, S):
    if c.get("groups"): return '<div class="sets">' + "".join(f'<div><h3>{e(g["heading"])}</h3>{tiles(g, S)}</div>' for g in c["groups"]) + "</div>"
    out = ""
    for i, x in enumerate(c["items"], 1):
        if not x["art"].startswith("<svg") or re.search(r"<script|<foreignObject|\son\w+=|href=", x["art"], re.I): raise SystemExit(f"tile {x['title']}: art must be a plain inline SVG")
        art = x["art"].replace("<svg", '<svg aria-hidden="true"', 1)
        if x["title"] in LINKS: art = f'<a href="{e(LINKS[x["title"]])}" tabindex="-1">{art}</a>'
        out += f'<li>{art}<b><span>{i}</span> {t(x["title"])}</b></li>'
    side = c.get("side")
    return f'<ol class="tiles">{out}</ol>' + (f'<div><h3>{e(side["heading"])}</h3><div class="chips">' + "".join(f"<span>{t(x)}</span>" for x in side["items"]) + "</div></div>" if side else "")

def photo(x, i=0):
    src = x["src"]
    if not re.fullmatch(r"[\w./-]+\.(jpe?g|png|webp)", src, re.I) or src.startswith("/") or ".." in src: raise SystemExit(f"photo {src!r}: use a relative path to a jpg, png or webp")
    when = "<b>" + e(x["time"]) + "</b> " if x.get("time") else ""
    cap = f'<figcaption>{when}{t(x["caption"])}</figcaption>' if x.get("caption") else ""
    return f'<figure style="--t:{(-1.6, 1.3, -.7, 1.8)[i % 4]}deg"><img src="{e(src)}" alt="{e(x["alt"])}" style="aspect-ratio:{float(x.get("ratio", 1))}">{cap}</figure>'

def photos(c, S):
    out = f'<div class="photos{" wide" if len(c["photos"]) == 1 else " two" if len(c["photos"]) == 2 else " three" if len(c["photos"]) == 3 else ""}">' + "".join(photo(x, i) for i, x in enumerate(c["photos"])) + "</div>"
    if not c.get("side_quote"): return out
    q, who = c["side_quote"]
    return f'<div class="duo">{out}<blockquote>“{e(q)}”<cite>{t(who)}</cite></blockquote></div>'

def quotes(c, S):
    cls = {"bubbles": "bubbles", "board": "board"}.get(c.get("style"), "in")
    return f'<div class="{cls}">' + (bulbs(22, 12) if cls == "board" else "") + "".join(f"<blockquote>“{e(q)}”<cite>{t(s)}</cite></blockquote>" for q, s in c["quotes"]) + "</div>"

def credits(c, S):
    rows = c.get("rows") or list(dict.fromkeys(x[1] for x in S["watch_list"]))
    return '<ul class="credits">' + "".join(f"<li>{t(x)}</li>" for x in rows) + "</ul>"

def body(c, S, i):
    try: return BODY[c["type"]](c, S)
    except (KeyError, TypeError, ValueError, IndexError) as x: raise SystemExit(f"Card {i + 1} ({c['type']}, {c.get('title', '')!r}): needs something that's missing from the card or stats.json ({type(x).__name__}: {x})")

BODY = dict(credits=credits, stacked=stacked, countup=countup, timeline=timeline, leaders=leaders, calendar=calendar, bars=bars, meter=meter, clock=clock, seats=seats, histogram=histogram, text=lambda c, S: "",
    columns=columns, quotes=quotes, tiles=tiles, photos=photos, shift=shift_rows, months=months, stars=stars,
    spread=lambda c, S: '<div class="spread">' + "".join(map(dots, c["rows"])) + "</div>",
    crowd=lambda c, S: '<div class="crowd" aria-hidden="true">' + TICKET + "".join(f'<svg viewBox="0 0 46 24" class="{"s" if i < c.get("lit", 0) else ""}"><use href="#tk"/></svg>' for i in range(c["count"])) + "</div>" + (columns(c, S) if c.get("columns") else ""),
    frames=lambda c, S: '<ul class="frames">' + "".join(f'<li class="{"hot" if b in c.get("hot", []) else ""}"><div><span>{t(a)}</span><small>{e(b)}</small></div></li>' for a, b in c["rows"]) + "</ul>",
    cans=lambda c, S: '<div class="cans">' + "".join(f'<div class="{"win" if x.get("win") else ""}"><div class="pile">{"<i></i>" * x["count"]}</div><div class="big">{e(num(x["big"]))}</div><h3>{e(x["heading"])}</h3><p>{e(x.get("text", ""))}</p></div>' for x in c["columns"]) + "</div>",
    pairs=lambda c, S: '<ul class="pairs">' + "".join(f"<li><span>{e(a)}</span><b>{e(num(b))}</b></li>" for a, b in c["rows"]) + "</ul>",
    ranks=lambda c, S: '<div class="lists">' + ol(c["items"], "first") + (f'<div><h3>{e(c["side"]["heading"])}</h3>{ol(c["side"]["items"])}</div>' if c.get("side") else "") + "</div>",
    compare=lambda c, S: '<table class="vs"><tr>' + "".join(f"<th>{e(h)}</th>" for h in c["heads"]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(num(v))}</td>" for v in r) + "</tr>" for r in c["rows"]) + "</table>")

THEMES = dict(night=DRIPS, fire=FLAMES, snow=SNOW, hearts=HEARTS, space=SPACE, confetti=CONFETTI)

def card(c, S, i):
    if c["type"] == "cover": return f'<section class="c" id="cover">{ROOM if c.get("scene") == "home" else STREET}<div class="sign">{bulbs(22, 7)}<h1>{e(c["title"])}</h1><p>{e(c.get("subtitle", ""))}</p></div></section>'
    tone = c.get("tone") or "abc"[i % 3]
    if c["type"] == "summary":
        lines = "<br>".join(f"<b>{e(a)}:</b> {t(b)}" for a, b in c.get("lines", []))
        return f'<section class="share {tone if tone != "b" else "a"}"><div class="in"><div class="stub"><h2>{e(c["title"])}</h2>{facts(c["facts"])}<p>{lines}</p><p class="sm">{e(c.get("note", ""))}</p></div><button class="hint">{e(TXT["shot"])}</button></div></section>'
    if c["type"] not in BODY: raise SystemExit(f"Unknown card type {c['type']!r}. Known: cover, summary, " + ", ".join(BODY))
    x = f'<h2>{e(c["title"])}</h2>' + (f'<p>{e(c["intro"])}</p>' if c.get("intro") else "") + body(c, S, i)
    art = c.get("art") or {}
    if art:
        if not art["svg"].startswith("<svg") or re.search(r"<script|<foreignObject|\son\w+=|href=", art["svg"], re.I): raise SystemExit("art must be a plain inline SVG")
        pic = art["svg"].replace("<svg", f'<svg aria-hidden="true" class="{"tile" if art.get("tile") else ""}"', 1)
        if art.get("at") != "quote":
            top = f'<h2>{e(c["title"])}</h2>' + (f'<p>{e(c["intro"])}</p>' if c.get("intro") else "")
            x = x.replace(top, f'<div class="withart"><div>{top}</div>{pic}</div>', 1)
    head, x = x, ""
    if c.get("facts"): x += facts(c["facts"])
    if c.get("changes"): x += deltas(c["changes"])
    if c.get("quote"):
        x += "".join(f'<blockquote>“{e(q)}”<cite>{t(s)}</cite></blockquote>' for q, s in (c["quote"] if isinstance(c["quote"][0], list) else [c["quote"]]))
    if c.get("snapshot"): x = f'<div class="aside"><div>{x}</div>{photo(c["snapshot"], 1)}</div>'
    if art.get("at") == "quote": x = f'<div class="withart low"><div>{x}</div>{pic}</div>'
    x = head + x
    if c.get("note"): x += f'<p class="sm">{e(c["note"])}</p>'
    decor = THEMES.get(c.get("theme"), "")
    if c.get("theme") and not decor: raise SystemExit(f"Card {i + 1}: theme {c['theme']!r} is not one of {', '.join(THEMES)}")
    return f'<section class="{tone} {c["theme"] if decor else ""}">{decor}<div class="in">{x}</div></section>'

JS = """{const $=i=>document.getElementById(i),k=$('deck'),n=k.children.length;$('bar').innerHTML='<i></i>'.repeat(n);let c=0;const shot=on=>{document.body.classList.toggle('shot',on)};
const mark=()=>{c=Math.round(k.scrollLeft/k.clientWidth);[...$('bar').children].forEach((b,i)=>b.classList.toggle('on',i<=c));$('prev').disabled=!c;if(!k.children[c].classList.contains('share'))shot(false);$('next').textContent=c==n-1?$('next').dataset.again:$('next').dataset.next;more()};
const more=()=>{const s=k.children[c];$('more').hidden=!s||s.scrollHeight-s.clientHeight-s.scrollTop<24};[...k.children].forEach(s=>s.addEventListener('scroll',more,{passive:true}));addEventListener('load',more);document.fonts&&document.fonts.ready.then(more);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,go=i=>k.scrollTo({left:i*k.clientWidth,behavior:calm?'auto':'smooth'}),next=()=>go(c==n-1?0:c+1),prev=()=>go(Math.max(0,c-1));
$('next').onclick=next;$('prev').onclick=prev;$('more').onclick=()=>{const s=k.children[c];s.scrollBy({top:s.clientHeight*.8,behavior:calm?'auto':'smooth'})};k.addEventListener('scroll',mark,{passive:true});addEventListener('resize',mark);
k.addEventListener('click',e=>{const s=e.target.closest('.share');if(s&&!e.target.closest('a')){shot(!document.body.classList.contains('shot'));more()}});addEventListener('keydown',e=>{if(e.key=='Escape')shot(false);if(e.key=='ArrowRight'){e.preventDefault();next()}if(e.key=='ArrowLeft'){e.preventDefault();prev()}});mark()}"""

def share_card(C, S):
    """Every deck ends on one card made to be screenshotted. Write one from the stats if it's missing."""
    have = [c for c in C["cards"] if c["type"] == "summary"]
    if have:
        if C["cards"][-1]["type"] != "summary": C["cards"].remove(have[-1]); C["cards"].append(have[-1]); print("Moved the summary card to the end, where people look for it")
        return
    if C.get("lang", "en")[:2] != "en": raise SystemExit("Add a summary card as the last card, in the page's language. It's the one people share.")
    d, t, L = S.get("diary") or {}, S.get("theater") or {}, S.get("watch_list") or []
    hours = (S.get("runtime") or {}).get("hours")
    facts = [[n, (one if n == 1 else many)] for n, one, many in ((d.get("watches"), "watch", "watches"), (d.get("titles") if d.get("titles") != d.get("watches") else None, "different title", "different titles"), (t.get("trips"), "theater trip", "theater trips"), (round(hours) if hours and not S["runtime"]["watches_without_runtime"] else None, "hour", "hours")) if n]
    top = max((x[3] for x in L if x[3]), default=None); best = list(dict.fromkeys(x[1] for x in L if x[3] == top)) if top else []
    lines = ([["Top rated", " and ".join(best)]] if 0 < len(best) < 3 else []) + ([["Most watched", f"{d['repeats'][0][0]}, {d['repeats'][0][1]} times"]] if d.get("repeats") and (len(d["repeats"]) == 1 or d["repeats"][0][1] > d["repeats"][1][1]) else []) + ([["First and last", f"{d['first']['title']}, then {d['last']['title']}"]] if d.get("first") and d["first"] != d["last"] else [])
    C["cards"].append(dict(type="summary", title=C["title"], facts=facts, lines=lines)); print("No summary card, so one was added from the stats. Write your own for a better one")

def main():
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    C, S = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
    share_card(C, S)
    for k, v in C.get("links", {}).items():
        if not v.startswith("https://"): raise SystemExit(f"link for {k!r} must start with https://")
        LINKS[k] = v
    for k, v in C.get("labels", {}).items():
        if k not in TXT: raise SystemExit(f"label {k!r}: use one of {', '.join(TXT)}")
        if k in ("months", "days") and len(v.split()) != (12 if k == "months" else 7): raise SystemExit(f"label {k}: give all of them, separated by spaces")
        TXT[k] = v
    want = C.get("palette", {}); want = {"preset": want} if isinstance(want, str) else dict(want); name = want.pop("preset", "marquee")
    if name not in PALETTES: raise SystemExit(f"palette {name!r}: use one of {', '.join(PALETTES)}, or your own colors")
    pal = dict(zip(("main", "second", "accent", "pop", "ink"), PALETTES[name].split())); pal.update(want)
    for k, v in pal.items():
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", v): raise SystemExit(f"palette {k}: use a six-digit hex color")
    for a, b, least in (("pop", "main", 4.5), ("pop", "second", 4.5), ("ink", "pop", 7), ("ink", "accent", 4.5), ("accent", "main", 3), ("accent", "second", 3)):
        if contrast(pal[a], pal[b]) < least: print(f"Hard to read: {a} on {b} has contrast {contrast(pal[a], pal[b]):.1f}, needs {least}")
    page = f"""<!DOCTYPE html>
<html lang="{e(C.get("lang", "en"))}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(C["title"])}</title>
<meta name="claude:search" content="A swipeable year in review of one person's movies, in the style of a music app's yearly recap. Full-screen cards show totals, charts, favorites and short review quotes.">
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@800;900&family=Instrument+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>:root{{{";".join(f"--{k}:{v}" for k, v in pal.items())}}}{CSS}</style></head><body><div id="bar" aria-hidden="true"></div>
<main id="deck" tabindex="0" aria-label="Year in review cards">
{chr(10).join(card(c, S, i) for i, c in enumerate(C["cards"]))}
</main><nav><button id="prev">{e(TXT["back"])}</button><button id="next" data-next="{e(TXT["next"])}" data-again="{e(TXT["again"])}">{e(TXT["next"])}</button><button id="more" hidden>{e(TXT["more"])} <svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1 3.500l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2"/></svg></button></nav><script>{JS}</script></body></html>"""
    open(sys.argv[3], "w", encoding="utf-8").write(page); print(len(C["cards"]), "cards ->", sys.argv[3])

if __name__ == "__main__": main()
