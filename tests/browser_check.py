#!/usr/bin/env python3
"""Real-browser check (optional). Needs:  pip install playwright && playwright install chromium
Opens every scenario at phone sizes; fails on any JavaScript error or anything off-screen.
Usage:  python3 tests/browser_check.py"""
import os, re, pathlib, sys
from playwright.sync_api import sync_playwright
URL = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
OVER = "(()=>{let m=0;const vis=e=>e.checkVisibility?e.checkVisibility({visibilityProperty:true}):e.offsetParent!==null;document.querySelectorAll('body *').forEach(e=>{if(!vis(e))return;const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;m=Math.max(m,r.right-window.innerWidth);});return Math.round(m);})()"   # fixed elements count too (the hub header slipped past offsetParent)
TEXT = "(()=>{let n=0;const vis=e=>e.checkVisibility?e.checkVisibility({visibilityProperty:true}):e.offsetParent!==null;document.querySelectorAll('body *').forEach(e=>{if(e.closest('svg')||!vis(e))return;const t=[...e.childNodes].filter(x=>x.nodeType===3).map(x=>x.textContent).join(' ').replace(/\\s+/g,' ').trim();if(t.length<2)return;const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;const fs=parseFloat(getComputedStyle(e).fontSize),w=t.split(' ').filter(x=>/[A-Za-z0-9]/.test(x)).length;if(fs<(w>=6?15:13)-.01)n++;});return n;})()"   # the text floor: 15 px for anything read as a sentence (six words or more), 13 px for captions; SVG numerals exempt
SMALL = "(()=>{let n=0;const vis=e=>e.checkVisibility?e.checkVisibility({visibilityProperty:true}):e.offsetParent!==null;document.querySelectorAll('button').forEach(e=>{if(!vis(e))return;const r=e.getBoundingClientRect();if(r.width<2||r.height<2||r.bottom<0||r.top>innerHeight)return;if(r.height<44||r.width<44)n++;});return n+100*(()=>{let n=0;const vis=e=>e.checkVisibility?e.checkVisibility({visibilityProperty:true}):e.offsetParent!==null;document.querySelectorAll('body *').forEach(e=>{if(e.closest('svg')||!vis(e))return;const t=[...e.childNodes].filter(x=>x.nodeType===3).map(x=>x.textContent).join(' ').replace(/\\s+/g,' ').trim();if(t.length<2)return;const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;const fs=parseFloat(getComputedStyle(e).fontSize),w=t.split(' ').filter(x=>/[A-Za-z0-9]/.test(x)).length;if(fs<(w>=6?15:13)-.01)n++;});return n;})();})()"   # buttons under 44 px tall or wide, plus 100 per text under the floor
errs, rows = [], []
def play_real(pg, w, idx, variant, label, need):   # a scenario played to the end with real taps: decisions by visible text, valve, governor, supply and panel buttons, the fast-forward button
    pg.goto(URL); pg.wait_for_timeout(250)
    if pg.is_visible('#b-start'): pg.click('#b-start')
    pg.evaluate("window.FORCE_V={%d:'%s'}" % (idx, variant)); pg.click('.scen[data-i="%d"]' % idx); pg.wait_for_timeout(200); pg.evaluate("window.FORCE_V=undefined")
    panel = None; ff_used = 0
    def valve_to(k, lo, hi, psi):   # gate a valve with Crack + / Gate − until its gauge reads in band at this pump pressure
        o = pg.evaluate("S.valves['%s'].open" % k); lp = psi * (0.45 + 0.55 * o / 100)
        if o == 0 or (lp < lo and o < 100): pg.click('#valve-%s [data-a="crack"]' % k)
        elif lp > hi and o > 25: pg.click('#valve-%s [data-a="gate"]' % k)
    def governor_to(target):
        if pg.evaluate("S.mode") != 'psi': pg.click('#b-psi'); return
        sp = pg.evaluate("S.set")
        if sp < target - 5: pg.click('#b-up')
        elif sp > target + 5: pg.click('#b-dn')
    for _ in range(1100):
        if pg.is_visible('#done'):
            if 'scenario complete' in pg.text_content('#done-title'): break
            pg.click('#b-next'); pg.wait_for_timeout(300); continue
        if pg.is_visible('#case-go'): pg.click('#case-go'); pg.wait_for_timeout(300); continue   # a Real Save opens on its case card
        if pg.is_visible('#briefov'): pg.click('#brief-go'); pg.wait_for_timeout(300); continue
        if pg.is_visible('#decov'):
            if pg.is_visible('#dec-opts'):
                t = pg.evaluate("DEC.s.dec.opts.find(o=>o.r==='good').t"); pg.locator('#dec-opts button', has_text=re.compile('^' + re.escape(t) + '$')).first.click(); pg.wait_for_timeout(200)
            pg.click('#dec-go'); pg.wait_for_timeout(300); continue
        st, two, key, hk = pg.evaluate("(()=>{const c=CAMP[S.camp],m=c.missions[S.mission];const j=stepsDone.findIndex(x=>!x);const s=j<0?null:m.steps[j];return [s?s.t:'',s&&s.two?s.two:null,c.evKey||null,s&&s.k&&s.lo?[s.k,s.lo,s.hi]:null];})()")
        if panel is None and pg.evaluate("S.mission>=1"): panel = pg.evaluate(OVER) + 1000 * pg.evaluate(SMALL)
        band = re.search(r'(\d+)–(\d+)', st)
        if hk and not two: band = None
        if pg.evaluate("!!CAMP[S.camp].fillSite&&S.running&&S.primed&&totalFlow()<20&&!S.fill"):   # recirculate between tankers, as a pump operator would
            try: pg.click('#s-fill', timeout=3000)
            except Exception: pass   # the mission ended under the tap: the result screen is handled on the next pass
            pg.wait_for_timeout(300); continue
        if st == '': pass
        elif st.startswith('RPM mode, 1,000'):
            if pg.evaluate("S.mode") != 'rpm': pg.click('#b-rpm')
            elif pg.evaluate("S.rpm") < 1050: pg.click('#b-up')
            elif pg.evaluate("S.rpm") > 1250: pg.click('#b-dn')
        elif 'Clear the ice' in st: pg.click('#dh-ice'); pg.wait_for_timeout(600)
        elif 'Connect hard suction' in st: pg.click('#s-hard')
        elif 'Connect the hydrant line' in st: pg.click('#s-supply')
        elif 'Open the intake gate' in st: pg.click('#miv-open')
        elif 'to the FDC' in st and st.startswith('Connect'): pg.click('#s-fdc')
        elif 'up the west stair connected' in st: pg.click('#s-relay')
        elif 'Transfer valve set for pressure' in st:
            if pg.evaluate("S.rpm>1100"): pg.click('#b-idle')
            else: pg.click('#x-pres'); pg.wait_for_timeout(150); pg.click('#b-psi')
        elif 'Every discharge closed' in st:
            for k in pg.evaluate("Object.keys(S.valves).filter(k=>S.valves[k].open>0&&document.getElementById('valve-'+k))"): pg.click('#valve-%s [data-a="close"]' % k)
        elif st.startswith('Run the primer'):
            if not pg.evaluate("S.primerOn||S.primed"): pg.click('#s-primer')
        elif st.startswith('Primer off'):
            if pg.evaluate("S.primerOn"): pg.click('#s-primer')
        elif 'Back-flush the dry hydrant' in st:
            if pg.evaluate("S.flushT<=0"): pg.click('#dh-flush')
        elif 'Past 15' in st or st.startswith('Primed'): pass
        elif 'on the pad' in st:
            if pg.is_visible('#b-ff'): pg.click('#b-ff'); ff_used += 1
        elif 'Connect the fill line' in st: pg.click('#s-relay')
        elif 'Tanker nearly full' in st:
            if pg.evaluate("!!S.tk&&(S.tk.near||S.tk.full)"):
                if pg.evaluate("S.valves.rear4.open") > 25: pg.click('#valve-rear4 [data-a="gate"]')
                elif pg.evaluate("S.tk.full"): pg.click('#valve-rear4 [data-a="close"]')
        elif 'crack the tank fill' in st:
            if not pg.evaluate("S.fill"): pg.click('#s-fill')
        elif hk and not two:
            k, lo, hi = hk
            if pg.is_visible('#b-ff') and pg.evaluate("S.valves['%s'].open===100" % k): pg.click('#b-ff'); ff_used += 1
            elif pg.evaluate("S.valves['%s'].open" % k) < 100: pg.click('#valve-%s [data-a="crack"]' % k)
            else: governor_to((lo + hi) / 2)
        elif two:
            top = max(two, key=lambda x: x['lo']); governor_to((top['lo'] + top['hi']) / 2); psi = pg.evaluate("S.set")
            for x in two:
                if x is top:
                    if pg.evaluate("S.valves['%s'].open" % x['k']) < 100: pg.click('#valve-%s [data-a="crack"]' % x['k'])
                else: valve_to(x['k'], x['lo'], x['hi'], psi)
            if pg.is_visible('#b-ff'): pg.click('#b-ff'); ff_used += 1
        elif 'Engage the pump' in st: pg.click('#s-pump')
        elif 'Confirm tank-to-pump open' in st or 'Open tank-to-pump' in st:
            if not pg.evaluate("S.ttp"): pg.click('#s-ttp')
        elif st.startswith('Open #1 front'): pg.click('#valve-front [data-a="crack"]')
        elif st.startswith('Open the deck gun'): pg.click('#valve-deck [data-a="crack"]')
        elif st.startswith('Open #3 rear'): pg.click('#valve-rear3 [data-a="crack"]')
        elif st.startswith('Open #2 rear'): pg.click('#valve-rear2 [data-a="crack"]')
        elif st.startswith('Open #4 rear'): pg.click('#valve-rear4 [data-a="crack"]')
        elif 'Connect the second 5"' in st: pg.click('#s-relay')
        elif 'Connect the supply line' in st or 'Connect the 5" supply' in st: pg.click('#s-supply')
        elif 'Tanker pumping' in st or 'Open the hydrant' in st: pg.click('#s-hyd')
        elif 'Open the MIV' in st: pg.click('#miv-open')
        elif 'Bleed the air' in st: pg.click('#s-bleed')
        elif 'Close tank-to-pump' in st:
            if pg.evaluate("S.ttp"): pg.click('#s-ttp')
        elif 'Thermal camera check' in st: pg.click('#ev-cam'); pg.wait_for_timeout(600)
        elif 'Throttle back until the intake' in st:
            if pg.evaluate("S.cavOn||resDemand()<10"): pg.click('#b-dn')
        elif st.startswith('Shut down #1 front'): pg.click('#valve-front [data-a="close"]')
        elif st.startswith('Shut down #3 rear'): pg.click('#valve-rear3 [data-a="close"]')
        elif 'Throttle to idle' in st: pg.click('#b-idle')
        elif 'Close all discharges' in st:
            for k in pg.evaluate("Object.keys(S.valves).filter(k=>S.valves[k].open>0&&document.getElementById('valve-'+k))"): pg.click('#valve-%s [data-a="close"]' % k)
        elif 'Disengage the pump' in st:
            if pg.evaluate("S.rpm<=950"): pg.click('#s-pump')
        elif band:
            k = key or ('rear3' if st.startswith('FDC line') else 'deck' if 'deck gun' in st.lower() else 'rear3' if '#3 rear' in st else 'rear4' if '#4 rear' in st else 'rear2' if '#2 rear' in st else 'front')
            lo, hi = int(band.group(1)), int(band.group(2))
            if pg.is_visible('#b-ff') and pg.evaluate("S.valves['%s'].open===100" % k): pg.click('#b-ff'); ff_used += 1
            elif pg.evaluate("S.valves['%s'].open" % k) < 100: pg.click('#valve-%s [data-a="crack"]' % k)
            else: governor_to((lo + hi) / 2)
        pg.wait_for_timeout(400)
    ok = pg.is_visible('#done') and 'scenario complete' in pg.text_content('#done-title') and pg.evaluate('S.score') == 100 and need(pg)
    if not ok: print(label + ' run detail:', pg.evaluate("JSON.stringify({score:S.score,mission:S.mission,inc:S.incidents,step:(()=>{const m=CAMP[S.camp].missions[S.mission];const j=stepsDone.findIndex(x=>!x);return j<0?'':m.steps[j].t;})()})"))
    rows.append((w, label + ' panel', panel if panel is not None else 99)); rows.append((w, label + ' (full, fast-forward x%d)' % ff_used, (pg.evaluate(OVER) + 1000 * pg.evaluate(SMALL)) + (0 if ok else 99)))
def ev_play(pg, w): play_real(pg, w, 10, 'A', 'EV fire', lambda pg: 'upwind/?scn=liion' in pg.inner_html('#done-body'))
EXE = '/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None   # the preinstalled Chromium, like the other modules' checks

# ---- Milestone 10 (lean finish): every activity to the end with real taps at 390 px, when PC_ALL=1 ----
# The suite's pump bot (tests/qa.js) moved into the page: it reads the live step and names the control; this script taps it for real.
def ctl_policy():
    src = (pathlib.Path(__file__).resolve().parent / 'qa.js').read_text()
    def fn(name):
        i = src.index('function ' + name + '('); j = src.index('\nfunction ', i + 1) if '\nfunction ' in src[i + 1:] else len(src)
        return src[i:j]
    body = '\n'.join(fn(n) for n in ('valveKeyFromText', 'band', 'openFull', 'stepAct', 'upkeep'))
    body = re.sub(r"click\('([a-z0-9-]+)'\)", r"Q.push('\1')", body)
    body = body.replace("click(want==='volume'?'x-vol':'x-pres')", "Q.push(want==='volume'?'x-vol':'x-pres')")
    body = re.sub(r"api\.setValve\(([^,]+),'(\w+)'\)", r"Q.push({v:\1,a:'\2'})", body)
    body = re.sub(r"setPsi\((.+?)\);", r"Q.push({psi:\1});", body)
    body = re.sub(r"S\.valves\[([^\]]+)\]\.open=(?!=)([^;]+);", r"Q.push({vo:\1,n:\2});", body)
    body = body.replace("S.foamPct=3;", "Q.push({sel:'#foam [data-pct=\"3\"]'});").replace("S.eductPct=3;", "Q.push({sel:'[data-ep=\"3\"]'});")
    body = body.replace("api.resDemand()", "resDemand()").replace("api.DEC()", "DEC").replace("api.totalFlow()", "totalFlow()").replace("errors.push(", "ERR.push(")
    assert "api." not in body and "click(" not in body and "setPsi(" not in body, body
    return ("window.__ctl=(function(){const Q=[],ERR=[];" + body +
            "\nreturn function(){Q.length=0;const c=CAMP[S.camp],m=c.missions[S.mission];const j=stepsDone.findIndex(x=>!x);if(j>=0&&S.running&&!DEC)stepAct(c,m,j,m.steps[j]);upkeep(c);return Q.slice();};})();")
CTL_POLICY = None
def play_bot(pg, w, idx, variant, label, need):
    global CTL_POLICY
    if CTL_POLICY is None: CTL_POLICY = ctl_policy()
    pg.goto(URL); pg.wait_for_timeout(250)
    if pg.is_visible('#b-start'): pg.click('#b-start')
    pg.evaluate("window.FORCE_V={%d:'%s'}" % (idx, variant)); pg.click('.scen[data-i="%d"]' % idx); pg.wait_for_timeout(200); pg.evaluate("window.FORCE_V=undefined"); pg.evaluate(CTL_POLICY)
    panel = None; ff_used = 0
    def tapsel(sel):
        try: pg.locator(sel).first.click(timeout=1500)
        except Exception: pass
    def act(a):
        if isinstance(a, str): tapsel('#' + a); return
        if 'v' in a: tapsel('#valve-%s [data-a="%s"]' % (a['v'], a['a'])); return
        if 'vo' in a:
            o = pg.evaluate("S.valves['%s'].open" % a['vo']); n = a['n']
            if n == 0 and o > 0: tapsel('#valve-%s [data-a="close"]' % a['vo'])
            elif o < n: tapsel('#valve-%s [data-a="crack"]' % a['vo'])
            elif o > n: tapsel('#valve-%s [data-a="gate"]' % a['vo'])
            return
        if 'psi' in a:
            if pg.evaluate("S.mode") != 'psi': tapsel('#b-psi'); return
            for _ in range(3):
                sp = pg.evaluate("S.set")
                if sp < a['psi'] - 5: tapsel('#b-up')
                elif sp > a['psi'] + 5: tapsel('#b-dn')
                else: break
            return
        if 'sel' in a: tapsel(a['sel'])
    for _ in range(1100):
        if pg.is_visible('#done'):
            if 'scenario complete' in pg.text_content('#done-title'): break
            pg.click('#b-next'); pg.wait_for_timeout(300); continue
        if pg.is_visible('#case-go'): pg.click('#case-go'); pg.wait_for_timeout(300); continue
        if pg.is_visible('#briefov'): pg.click('#brief-go'); pg.wait_for_timeout(300); continue
        if pg.is_visible('#decov'):
            if pg.is_visible('#dec-opts'):
                t = pg.evaluate("DEC.s.dec.opts.find(o=>o.r==='good').t"); pg.locator('#dec-opts button', has_text=re.compile('^' + re.escape(t) + '$')).first.click(); pg.wait_for_timeout(200)
            pg.click('#dec-go'); pg.wait_for_timeout(300); continue
        if panel is None and pg.evaluate("S.mission>=1"): panel = pg.evaluate(OVER) + 1000 * pg.evaluate(SMALL)
        acts = pg.evaluate("__ctl()")
        for a in acts[:6]: act(a)
        if not acts and pg.is_visible('#b-ff'): pg.click('#b-ff'); ff_used += 1
        pg.wait_for_timeout(400)
    ok = pg.is_visible('#done') and 'scenario complete' in pg.text_content('#done-title') and pg.evaluate('S.score') == 100 and need(pg)
    if not ok: print(label + ' run detail:', pg.evaluate("JSON.stringify({score:S.score,mission:S.mission,inc:S.incidents,step:(()=>{const m=CAMP[S.camp].missions[S.mission];const j=stepsDone.findIndex(x=>!x);return j<0?'':m.steps[j].t;})(),err:__ctl.ERR||null})"))
    rows.append((w, label + ' panel', panel if panel is not None else 99)); rows.append((w, label + ' (full, fast-forward x%d)' % ff_used, (pg.evaluate(OVER) + 1000 * pg.evaluate(SMALL)) + (0 if ok else 99)))
def tool_check(pg, w, tag=''):   # Build my setup (2.28.0, the calm layout): the field tool with slow real taps on buttons found by their visible text
    GLOVE = "[...document.querySelectorAll('#toolov button')].filter(e=>e.offsetParent!==null).filter(e=>{const r=e.getBoundingClientRect();return r.height<55.5||r.width<55.5;}).length+[...document.querySelectorAll('#toolov input,#toolov textarea,#toolov select')].length"
    REC = "(()=>{const p=JSON.parse(localStorage.getItem('e102-pump-trainer')||'{}');return JSON.stringify([readiness(),(p.log||[]).length,(p.extra||[]).length,Object.keys(p.scen||{}).length]);})()"
    def tap(text, sel='#toolov button'):
        loc = pg.locator(sel, has_text=re.compile(text)).first; loc.scroll_into_view_if_needed(); loc.click(delay=260); pg.wait_for_timeout(520)   # press, hold, release; then let the half-second guard clear
    def m(): return pg.evaluate(OVER) + 1000 * pg.evaluate(SMALL) + 1000 * pg.evaluate(GLOVE)
    def row(name, ok=True): rows.append((w, tag + name, m() + (0 if ok else 99)))
    pg.goto(URL); pg.wait_for_timeout(300)
    if pg.is_visible('#b-start'): pg.click('#b-start'); pg.wait_for_timeout(200)
    before = pg.evaluate(REC)
    pg.locator('#menu button', has_text='Build my setup').first.click(delay=260); pg.wait_for_timeout(520)
    PIN = "(()=>{const b=document.querySelector('#toolov .bact');if(!b)return false;const r=b.getBoundingClientRect(),o=document.getElementById('toolov');return o.scrollHeight>o.clientHeight+80&&innerHeight-r.bottom>=-1&&innerHeight-r.bottom<48&&r.top>innerHeight/2;})()"   # the main button is pinned to the bottom of the screen (inside the overlay's edge padding) while there is more to scroll
    def node(text): tap(text, '#toolov .bnode')
    def body(): return pg.inner_text('#tool-body').upper()
    COUNT = "[...document.querySelectorAll('#tool-body button')].filter(e=>e.offsetParent!==null).length"
    row('tool build', pg.is_visible('#toolov') and not pg.is_visible('#menu') and 'This is your setup' in pg.inner_text('#tool-hint')); row('tool main button pinned', pg.evaluate(PIN) and pg.inner_text('#toolov .bact').strip().upper() == 'WHAT SHOULD I SEE?')
    row('tool build is short (ten buttons, no chips)', pg.evaluate(COUNT) <= 10 and pg.evaluate("document.querySelectorAll('#tool-body .bchip,#tool-body .bstep').length") == 0)
    node(r'Start from a preset'); row('tool presets', pg.evaluate(COUNT) == 7 and 'TWO HANDLINES OFF A HYDRANT' in body()); node(r'^Hydrant · 2 lines'); row('tool preset comes back to the setup', pg.evaluate("BMS.scr==='build'&&BMS.s.preset==='hyd2'")); tap(r'^What should I see\?$')
    t = pg.inner_text('#tool-body'); want = pg.evaluate("(()=>{const R=bmsCalc(BMS.s,BMS.map),M=R.me;return [M.pumpSet,M.pumpFlow,R.src.loSet,R.src.hiSet];})()")
    row('tool readings', ('%d\nPUMP PSI EST.' % want[0]) in t.upper() and 'GATE THIS LINE DOWN TO 80' in t.upper() and ('%d–%d' % (want[2], want[3])) in t and 'never a substitute' in t.lower() and 'NOZZLE +' not in t.upper())
    tap(r'^How figured$'); row('tool how figured', '0.434' in pg.inner_text('#tool-body')); tap(r'^Back to the readings$'); tap(r'^Change setup$')
    node(r'Water from'); row('tool water supply'); tap(r'^Draft$'); tap(r'^15 ft$'); tap(r'^Done$')
    node(r'Line 1'); row('tool line editor', 'MORE OPTIONS' in body() and 'GRADE, FEET' not in body()); pg.locator('#toolov .bstep button[aria-label="More"]').first.click(delay=260); pg.wait_for_timeout(300); tap(r'^Fog 185 @ 75$')
    tap(r'^\+ More options$'); row('tool line editor, more options', 'GRADE, FEET' in body() and 'GROUND FLOOR' in body() and 'MORE OPTIONS' not in body()); tap(r'^Done$')
    tap(r'^\+ Add a line$'); row('tool add a line'); node(r'^Deck gun$'); node(r'^Conditions'); row('tool conditions', 'WATER KEPT MOVING' not in body()); tap(r'^Below 32'); tap(r'^Wide open$'); row('tool conditions, freezing', 'PER DEPARTMENT SOP' in body()); tap(r'^Done$')
    row('tool conditions on the setup', 'BELOW 32°F' in body()); tap(r'^What should I see\?$')
    st = pg.evaluate("JSON.stringify(BMS.s)"); R = pg.evaluate("(()=>{const R=bmsCalc(BMS.s,BMS.map),M=R.me;return [M.pumpSet,M.pumpFlow,R.src.vacSet,M.keep,M.lines.length];})()"); t = body()
    row('tool edited setup readings', '"t":"draft"' in st and '"lift":15' in st and '"len":250' in st and '"noz":"f185"' in st and R[4] == 3 and R[3] == 150 and ('%d\nVACUUM IN. HG EST.' % R[2]) in t and ('%d\nPUMP PSI EST.' % R[0]) in t and 'BELOW FREEZING' in t and 'PER DEPARTMENT SOP' in t)
    # B2: a relay to an aerial, a rig downstream, a saved rig, a reading from the gauge, a saved setup
    tap(r'^Change setup$'); node(r'Start from a preset'); node(r'^Relay → aerial'); row('tool preset asks before replacing', 'AGAIN TO REPLACE THE SETUP YOU BUILT' in body() and pg.evaluate("BMS.s.src.t==='draft'")); node(r'^Relay → aerial'); row('tool relay build', pg.evaluate("BMS.scr==='build'&&BMS.s.rigs.length===2&&BMS.s.you===1&&BMS.s.rigs[1].lines[0].t==='aerial'") and pg.evaluate(COUNT) <= 14)
    node(r'Feeding you'); row('tool rig editor', 'THIS IS MY RIG' in body()); tap(r'^1,500 gpm engine$'); row('tool typical rig picked', pg.evaluate("BMS.s.rigs[0].ref==='p1500'") and 'TYPICAL FIGURES' in body()); tap(r'^Done$'); tap(r'800 ft', '#toolov .bhz'); row('tool hose editor', 'TO YOU' in body()); tap(r'^Two lines$'); tap(r'^Done$')
    node(r'Line 1'); row('tool aerial editor', 'WHO PUMPS THE TIP?' in body() and 'LADDER PIPE' not in body()); tap(r'^\+ More options$'); row('tool aerial editor, more options', 'LADDER PIPE' in body() and 'CUSTOMIZE THIS AERIAL' in body()); tap(r'^100$'); tap(r'^60°$'); tap(r'^Done$')
    tap(r'^\+ Add another rig$'); row('tool add a rig', pg.evaluate(COUNT) == 3); node(r'A rig closer to the fire'); tap(r'^What should I see\?$')
    t = body(); R = pg.evaluate("(()=>{const R=bmsCalc(BMS.s,BMS.map),M=R.me;return [M.pumpSet,M.pumpFlow,R.rigs[0].pumpSet,BMS.s.rigs.length,BMS.s.rigs[1].lines[0].h,BMS.s.rigs[0].link.n,M.intake.set];})()")
    row('tool relay readings', R[3] == 3 and R[4] == 85 and R[5] == 2 and R[6] == 50 and '50\nINTAKE PSI EST.' in t and ('%d\nPUMP PSI EST.' % R[0]) in t and 'FEEDING YOU' in t and 'YOU SUPPLY' in t and ('%d PSI ·' % R[2]) in t and pg.evaluate(PIN))
    tap(r'^How figured$'); row('tool relay sums in how figured', 'FOR THE TIP 85 FT UP' in body()); tap(r'^Back to the readings$'); tap(r'^Change setup$')
    node(r'Save or open a setup'); row('tool save or open'); tap(r'^Save this setup$'); ok = 'Saved on this phone.' in pg.inner_text('#tool-body'); tap(r'^Back to the setup$')
    node(r'Water from'); node(r'Set a reading from the gauge'); row('tool a reading'); pg.locator('#toolov .bstep').first.locator('button[aria-label="Less"]').click(delay=260); pg.wait_for_timeout(300); tap(r'^Use this reading$')
    row('tool hydrant reading', ok and 'Your hydrant: about' in pg.inner_text('#tool-body') and pg.evaluate("BMS.s.src.q20>=100&&(()=>{const R=bmsCalc(BMS.s,BMS.map);return R.src.loSet===R.src.hiSet&&R.src.loSet===BMS.s.src.now;})()")); tap(r'^Done$'); tap(r'^Done$')
    node(r'Save or open a setup'); node(r'^My rigs'); row('tool my rigs, empty', 'BLANK ENGINE' not in body()); tap(r'^\+ More options$'); tap(r'^\+ Blank engine$'); tap(r'^Truck$'); tap(r'^7$', '#toolov .bkey'); tap(r'^4$', '#toolov .bkey')
    row('tool saved rig', pg.inner_text('#tool-rigname').strip().upper() == 'TRUCK 74' and pg.evaluate("BMS.my.length===1&&BMS.my[0].num==='74'")); tap(r'^Done$'); row('tool my rigs', 'TRUCK 74' in body()); tap(r'^Back to the setup$')
    node(r'Save or open a setup'); row('tool saved setups', 'TAP TO OPEN' in body()); node(r'tap to open'); row('tool saved setup asks before replacing', 'It replaces the setup you built' in pg.inner_text('#tool-body')); node(r'tap to open'); row('tool saved setup opened', pg.evaluate("BMS.scr==='build'&&BMS.s.rigs.length===3&&BMS.s.src.q20===0"))
    node(r'^Your rig'); tap(r'^\+ More options$'); tap(r'^Customize this rig$'); row('tool customize a rig', pg.inner_text('#tool-rigname').strip().upper() == 'ENGINE 10-2' and pg.evaluate("BMS.my.length===2&&BMS.s.rigs[BMS.s.you].ref===BMS.my[1].id&&BMS.my[1].pre.length===3")); tap(r'^Done$'); row('tool back on the setup', pg.evaluate("BMS.scr==='build'"))
    pg.click('#tool-close', delay=260); pg.wait_for_timeout(400); back = pg.is_visible('#menu') and not pg.is_visible('#toolov')
    kept = pg.evaluate("(()=>{const p=JSON.parse(localStorage.getItem('e102-pump-trainer')||'{}'),t=p.tool||{};return !!(t.setup&&t.setup.rigs.length===3&&t.saved.length===1&&t.rigs.length===2)&&readiness().total===20;})()") and pg.evaluate(REC) == before
    rows.append((w, tag + 'tool close, kept, not scored', (0 if back and kept else 99)))
    pg.goto(URL + '?tool=setup'); pg.wait_for_timeout(400); row('tool deep link', pg.is_visible('#toolov') and pg.evaluate("BMS&&BMS.s.rigs.length===3&&BMS.my.length===2"))
    pg.evaluate("(()=>{const p=JSON.parse(localStorage.getItem('e102-pump-trainer')||'{}');delete p.tool;localStorage.setItem('e102-pump-trainer',JSON.stringify(p));})()")
def lesson_full(pg, open_sel):   # the lesson to the end: the right answer tapped by its visible text, then Next / Finish
    pg.click(open_sel); pg.wait_for_timeout(300)
    for _ in range(40):
        if not pg.evaluate("(typeof LS!=='undefined'&&!!(LS&&LS.cfg))"): break
        good = pg.evaluate("LS.cfg.slides[LS.i].o.find(o=>o[1]==='good')[0]")
        pg.locator('[data-l="ans"]', has_text=re.compile('^' + re.escape(good) + '$')).first.click(delay=120); pg.wait_for_timeout(150)
        pg.click('#l-next', delay=120); pg.wait_for_timeout(250)
    return pg.evaluate("!(typeof LS!=='undefined'&&LS&&LS.cfg)")
def quiz_full(pg, q='QZ', ans='[data-q="ans"]', nxt='[data-q="next"]'):   # a quiz to the end: the right answer by its visible text, then Next / Results
    for _ in range(40):
        if not pg.evaluate("(typeof %s!=='undefined'&&!!(%s&&%s.qs&&%s.i<%s.qs.length))" % (q, q, q, q, q)): break
        a = pg.evaluate("%s.qs[%s.i].a" % (q, q)); pg.locator(ans, has_text=re.compile('^' + re.escape(a) + '$')).first.click(delay=120); pg.wait_for_timeout(120)
        pg.locator(nxt).first.click(delay=120); pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
def saved(pg, key, test):   # the record on this phone proves the activity finished
    return pg.evaluate("(()=>{const p=JSON.parse(localStorage.getItem('%s')||'{}');return %s;})()" % (key, test))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE) if EXE else p.chromium.launch()
    for w in (320, 375, 430):
        pg = b.new_page(viewport={'width': w, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(300)
        if pg.is_visible('#b-start'): pg.click('#b-start')
        pg.click('#h-set'); pg.wait_for_timeout(150); rows.append((w, 'settings', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('#set-close')
        pg.click('#b-lesson'); pg.wait_for_timeout(200); rows.append((w, 'lesson', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('[data-l="quit"]'); pg.wait_for_timeout(150)
        pg.click('#b-drills'); pg.wait_for_timeout(200); rows.append((w, 'drills', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('[data-q="go"][data-k="friction"]'); pg.wait_for_timeout(200); rows.append((w, 'drill q', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('[data-q="quit"]'); pg.wait_for_timeout(150)
        pg.click('#b-drills'); pg.wait_for_timeout(200); pg.locator('[data-q="go"]', has_text='Pump math').first.click(); pg.wait_for_timeout(300)   # Pump math (the merged drill) played to the end with real taps on the answer text
        for _ in range(8):
            ans = pg.evaluate("QZ.qs[QZ.i].a"); pg.locator('[data-q="ans"]', has_text=re.compile('^' + re.escape(ans) + '$')).first.click(); pg.wait_for_timeout(150); tap_next = pg.locator('[data-q="next"]').first; tap_next.click(); pg.wait_for_timeout(150)
        rows.append((w, 'pump math drill (full)', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)) + (0 if pg.evaluate("QZ.score===100") else 99))); pg.goto(URL); pg.wait_for_timeout(300)
        if pg.is_visible('#b-start'): pg.click('#b-start')
        pg.click('#b-progress'); pg.wait_for_timeout(200); rows.append((w, 'progress', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('#b-progclose'); pg.wait_for_timeout(150)
        pg.click('#b-inst'); pg.click('.scen[data-i="0"]'); pg.wait_for_timeout(150); pg.click('#brief-go'); pg.wait_for_timeout(400); pg.click('#inst-fab'); pg.wait_for_timeout(200); rows.append((w, 'instructor', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('#inst-close'); pg.wait_for_timeout(150)
        pg.goto(URL+'?drill=hydrant'); pg.wait_for_timeout(300); rows.append((w, 'daily link', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)) + (0 if pg.is_visible('#quizov') else 99)))
        pg.goto(URL); pg.evaluate("localStorage.setItem('preconnect-drill',JSON.stringify({on:true,inst:'Max',roster:['Jo','Sam'],who:'',start:new Date().toISOString()}))"); pg.goto(URL); pg.wait_for_timeout(300); rows.append((w, 'drill picker', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.click('.pc-drill-name'); pg.wait_for_timeout(200); rows.append((w, 'drill bar', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL)))); pg.evaluate("localStorage.removeItem('preconnect-drill')")
        if w == 375: ev_play(pg, w)
        if w == 320: play_real(pg, w, 11, 'B', 'Defensive fire B', lambda pg: True)
        if w == 320: play_real(pg, w, 12, 'B', 'Fill site B', lambda pg: 'Turn times' in pg.inner_html('#done-body'))
        if w == 430: play_real(pg, w, 13, 'A', 'One Meridian Plaza', lambda pg: 'In memory of Captain David P. Holcombe' in pg.inner_html('#done-body'))
        n = pg.evaluate("CAMP.length")
        for i in range(n):
            pg.goto(URL); pg.wait_for_timeout(250)
            if pg.is_visible('#b-start'): pg.click('#b-start')
            pg.click(f'.scen[data-i="{i}"]'); pg.wait_for_timeout(150)
            if pg.is_visible('#case-go'): pg.click('#case-go'); pg.wait_for_timeout(150)
            if pg.is_visible('#brief-go'): pg.click('#brief-go')
            pg.wait_for_timeout(700)
            rows.append((w, pg.evaluate("CAMP[S.camp].name").split(' — ')[0][:28], (pg.evaluate(OVER)+1000*pg.evaluate(SMALL))))
        tool_check(pg, w)
        if w == 320:   # large text on the narrowest phone
            pg.evaluate("localStorage.setItem('preconnect-settings',JSON.stringify({text:'large'}))"); tool_check(pg, w, 'large text '); pg.evaluate("localStorage.removeItem('preconnect-settings')")
            pg.evaluate("localStorage.setItem('preconnect-settings',JSON.stringify({contrast:'day'}))"); tool_check(pg, w, 'daylight '); pg.evaluate("localStorage.removeItem('preconnect-settings')")   # the bold sunlight look
        pg.close()
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(300)
    if pg.is_visible('#b-start'): pg.click('#b-start'); pg.wait_for_timeout(200)
    rows.append((844, 'landscape', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL))))
    pg.evaluate("localStorage.setItem('preconnect-settings',JSON.stringify({contrast:'day'}))"); pg.goto(URL); pg.wait_for_timeout(300)
    if pg.is_visible('#b-start'): pg.click('#b-start'); pg.wait_for_timeout(200)
    rows.append((844, 'daylight', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL))))
    pg.click('#h-set'); pg.wait_for_timeout(200)
    rows.append((844, 'settings land', (pg.evaluate(OVER)+1000*pg.evaluate(SMALL))))
    pg.click('#set-close'); pg.evaluate("localStorage.removeItem('preconnect-settings')"); tool_check(pg, 844, 'landscape ')
    pg.close()
    if os.environ.get('PC_ALL'):
        pg = b.new_page(viewport={'width': 390, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_timeout(250)
        if pg.is_visible('#b-start'): pg.click('#b-start')
        ok = lesson_full(pg, '#b-lesson') and saved(pg, 'e102-pump-trainer', "(p.extra||[]).some(r=>r.kind==='lesson'&&r.score===100)"); rows.append((390, 'ALL lesson (full)', 0 if ok else 99))
        for k in pg.evaluate("Object.keys(DRILLS)"):
            pg.goto(URL); pg.wait_for_timeout(250)
            if pg.is_visible('#b-start'): pg.click('#b-start')
            pg.click('#b-drills'); pg.wait_for_timeout(200); pg.click(f'[data-q="go"][data-k="{k}"]'); pg.wait_for_timeout(250); quiz_full(pg)
            rows.append((390, f'ALL drill {k} (full)', 0 if saved(pg, 'e102-pump-trainer', f"(p.extra||[]).some(r=>r.kind==='drill'&&r.id==='{k}'&&r.score===100)") else 99))
        for i in range(14):
            if i == 10: ev_play(pg, 390); continue
            play_bot(pg, 390, i, 'A', 'ALL scenario %d' % (i + 1), lambda pg: True)
        pg.close()

    b.close()
for r in rows: print(f"{'PASS' if r[2] <= 1 else 'FAIL'}  {r[0]}px  {r[1]:<30} overflow {r[2]%1000}px · buttons under 44px: {(r[2]//1000)%100} · text under floor: {r[2]//100000}")
print('JavaScript errors:', errs or 'none')
sys.exit(1 if [r for r in rows if r[2] > 1] or errs else 0)
