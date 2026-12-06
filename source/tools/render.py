#!/usr/bin/env python3
"""FLYING 제안서 렌더·검수 도구 (kit v2.0)

  python3 tools/render.py 제안서.html 결과폴더 [--langs ja,ko] [--no-mobile] [--sheet]

결과
  결과폴더/{lang}_NN.png        1600×900 슬라이드 이미지
  결과폴더/{data-pdf}_{lang}.pdf 언어별 PDF (1600×900, 배경 포함)
  결과폴더/m_{lang}_NN.png      390px 모바일 화면 (--no-mobile 이면 생략)
  결과폴더/sheet_{lang}.png     한 장에 모은 미리보기 (--sheet)
검사 (콘솔 출력, 하나라도 나오면 수정 후 다시 실행)
  overflow    슬라이드 밖으로 넘친 요소
  small-text  데스크톱 16px 미만 / 모바일 11px 미만 글자 (휴대폰 목업 안쪽 제외)
  m-overflow  모바일에서 화면 폭을 넘는 요소(가로 스크롤 상자 안은 제외)
  pair        <k>와 <j> 개수가 맞지 않는 요소
필요: pip install playwright && python3 -m playwright install chromium
      (시스템 Chrome 이 있으면 CHROME=/경로 로 지정 가능)
"""
import asyncio, os, sys
from pathlib import Path
from playwright.async_api import async_playwright

DESK_MIN, MOB_MIN = 16, 11
EXEMPT = '.devs,.dev,.phone'  # 휴대폰 화면 목업 안쪽은 '그림'으로 보고 글자 크기 검사에서 제외

CHECK_DESK = """([min,ex])=>{const out={overflow:[],small:[],pair:[]};
document.querySelectorAll('.slide').forEach((s,i)=>{const r=s.getBoundingClientRect();const k=r.width/1600;
 s.querySelectorAll('*').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')return;
  const q=e.getBoundingClientRect();if(!q.width||!q.height)return;
  if(q.bottom>r.bottom+1||q.right>r.right+1)out.overflow.push((i+1)+'p '+(e.className&&e.className.baseVal===undefined?e.className:e.tagName)+' :'+(e.textContent||'').trim().slice(0,24));
  const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
  if(own&&e.closest('svg')===null&&e.closest(ex)===null&&parseFloat(cs.fontSize)<min-0.1)out.small.push((i+1)+'p '+parseFloat(cs.fontSize)+'px :'+e.textContent.trim().slice(0,24));
 });
 s.querySelectorAll('*').forEach(e=>{const kk=[...e.children].filter(c=>c.tagName==='K').length,jj=[...e.children].filter(c=>c.tagName==='J').length;if(kk!==jj)out.pair.push((i+1)+'p '+e.tagName+'.'+e.className+' k'+kk+'/j'+jj)});
});return out}"""

CHECK_MOB = """([min,ex])=>{const W=innerWidth,out={over:[],small:[]};
document.querySelectorAll('.slide *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')return;
 const q=e.getBoundingClientRect();if(!q.width)return;
 if(!e.closest('.hscroll')&&q.right>W+1)out.over.push((e.className&&e.className.baseVal===undefined?e.className:e.tagName)+' :'+(e.textContent||'').trim().slice(0,24));
 const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
 if(own&&e.closest('svg')===null&&e.closest(ex)===null&&parseFloat(cs.fontSize)<min-0.1)out.small.push(parseFloat(cs.fontSize)+'px :'+e.textContent.trim().slice(0,24));
});return out}"""


async def run(html: Path, out: Path, langs, mobile=True, sheet=False):
    out.mkdir(parents=True, exist_ok=True)
    url = html.resolve().as_uri()
    kw = {'args': ['--no-sandbox']}
    if os.environ.get('CHROME'):
        kw['executable_path'] = os.environ['CHROME']
    elif Path('/usr/bin/google-chrome').exists():
        kw['executable_path'] = '/usr/bin/google-chrome'
    problems = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(**kw)
        for lang in langs:
            pg = await b.new_page(viewport={'width': 1624, 'height': 1000})
            await pg.goto(f'{url}#{lang}')
            await pg.wait_for_timeout(1500)
            base = await pg.evaluate("document.documentElement.dataset.pdf||'proposal'")
            r = await pg.evaluate(CHECK_DESK, [DESK_MIN, EXEMPT])
            for key, label in (('overflow', 'overflow'), ('small', 'small-text'), ('pair', 'pair')):
                for x in r[key][:30]:
                    print(f'[{lang}] {label}: {x}'); problems += 1
            wraps = await pg.query_selector_all('.wrap')
            for i, e in enumerate(wraps):
                await e.screenshot(path=str(out / f'{lang}_{i:02d}.png'))
            await pg.pdf(path=str(out / f'{base}_{lang}.pdf'), width='1600px', height='900px', print_background=True)
            await pg.close()
            print(f'[{lang}] 슬라이드 {len(wraps)}장 · PDF {base}_{lang}.pdf')
            if mobile:
                ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
                mp = await ctx.new_page()
                await mp.goto(f'{url}#{lang}')
                await mp.wait_for_timeout(1200)
                sw = await mp.evaluate('[document.documentElement.scrollWidth, innerWidth]')
                if sw[0] > sw[1] + 1:
                    print(f'[{lang}] m-overflow: 페이지 전체 가로 넘침 {sw}'); problems += 1
                m = await mp.evaluate(CHECK_MOB, [MOB_MIN, EXEMPT])
                for x in m['over'][:30]:
                    print(f'[{lang}] m-overflow: {x}'); problems += 1
                for x in m['small'][:30]:
                    print(f'[{lang}] m-small-text: {x}'); problems += 1
                for i, e in enumerate(await mp.query_selector_all('.wrap')):
                    await e.screenshot(path=str(out / f'm_{lang}_{i:02d}.png'))
                await ctx.close()
        await b.close()
    if sheet:
        make_sheets(out, langs)
    print('검사 결과:', '문제 없음' if problems == 0 else f'{problems}건 확인 필요')


def make_sheets(out: Path, langs):
    try:
        from PIL import Image
    except ImportError:
        print('미리보기 시트는 Pillow 필요: pip install pillow'); return
    for lang in langs:
        files = sorted(out.glob(f'{lang}_[0-9][0-9].png'))
        if not files:
            continue
        cols, tw = 4, 480
        th = int(tw * 9 / 16)
        rows = (len(files) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw + (cols + 1) * 16, rows * th + (rows + 1) * 16), '#F0F0F0')
        for n, f in enumerate(files):
            im = Image.open(f).convert('RGB').resize((tw, th))
            sheet.paste(im, (16 + (n % cols) * (tw + 16), 16 + (n // cols) * (th + 16)))
        sheet.save(out / f'sheet_{lang}.png')
        print(f'미리보기 시트: sheet_{lang}.png')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    langs = ['ja', 'ko']
    for a in sys.argv:
        if a.startswith('--langs='):
            langs = a.split('=', 1)[1].split(',')
    asyncio.run(run(Path(sys.argv[1]), Path(sys.argv[2]), langs, '--no-mobile' not in sys.argv, '--sheet' in sys.argv))
