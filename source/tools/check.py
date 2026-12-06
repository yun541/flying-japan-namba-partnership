#!/usr/bin/env python3
"""FLYING 제안서 문안·규칙 검사 (kit v2.0)

  python3 tools/check.py 작업폴더/index.html

확인 항목 (ERROR 는 반드시 고치고, WARN 은 판단해서 고친다)
  ERROR  남은 자리표시자 【…】 / ○○ / 〇〇
  ERROR  금지 표현 (보장·독점·상위 노출 등 약속형 문구, 폐기 프로젝트명)
  WARN   1위·최초·유일 — 공식 출처가 같은 장에 있는지 확인
  ERROR  <html> 필수 속성(data-lang, data-pdf, data-title-ko, data-title-ja) 누락
  ERROR  core/deck.css · core/deck.js 를 링크하지 않음, 또는 다른 웹폰트 사용
  WARN   custom.css 의 16px 미만 글자, 팔레트 밖 색상, 그라데이션
  WARN   1MB 넘는 이미지 (1400px 이하 JPEG 권장)
  WARN   <k> 만 있고 <j> 가 없는 문장 (자동 판정이 어려운 경우는 render.py 의 pair 검사로 재확인)
"""
import re, sys
from pathlib import Path

BANNED = {
    # 약속·과장
    '보장': '성과·순위·매출을 약속하는 표현 금지',
    '독점': '검색·채널 독점 주장 금지',
    '상위 노출': '노출 순위 약속 금지',
    '지식인 공식': '네이버 지식인 공식답변 주장 금지',
    '반드시 매출': '매출 약속 금지',
    '保証': '성과 약속 금지',
    'No.1': '순위 주장 금지',
    '独占': '독점 주장 금지',
    '必ず売上': '매출 약속 금지',
    '上位表示': '노출 순위 약속 금지',
    # FLYING 내부 규칙
    '81/82': '폐기된 프로젝트. 언급 금지',
    '추천안': 'A/B 중 추천안을 정하지 않는다(고객이 선택)',
    'おすすめプラン': '추천안 표기 금지',
    '시작안': '시작안 표기 금지',
}
CHECK_SOURCE = ['1위', '1位', '최초', '初の', '유일', '唯一']  # 출처가 함께 있어야 하는 표현
PALETTE = {'#0f4dbf', '#073d8c', '#292929', '#5a616b', '#e3e5e9', '#f7f8fa', '#f0f0f0', '#ffffff', '#fff',
           '#eaf3ff', '#d0e4ff', '#a3c9ff', '#6ba8ff', '#16181b', '#000', '#000000'}


def main(p: Path):
    html = p.read_text(encoding='utf-8')
    errs, warns = [], []
    text = re.sub(r'<style.*?</style>|<script.*?</script>', ' ', html, flags=re.S)
    plain = re.sub(r'<[^>]+>', ' ', text)

    for m in re.finditer(r'【[^】]{0,40}】|○{2,}|〇{2,}', plain):
        errs.append(f'자리표시자 남음: {m.group(0)}')
    for w, why in BANNED.items():
        for m in re.finditer(re.escape(w), plain):
            ctx = plain[max(0, m.start() - 20):m.end() + 20].replace('\n', ' ').strip()
            errs.append(f'금지 표현 "{w}" ({why}) … {ctx}')

    for w in CHECK_SOURCE:
        for m in re.finditer(re.escape(w), plain):
            ctx = plain[max(0, m.start() - 20):m.end() + 20].replace('\n', ' ').strip()
            warns.append(f'"{w}" — 같은 장에 공식 출처가 있는지 확인 … {ctx}')

    tag = re.search(r'<html[^>]*>', html)
    for a in ('data-lang', 'data-pdf', 'data-title-ko', 'data-title-ja'):
        if not tag or a not in tag.group(0):
            errs.append(f'<html> 속성 누락: {a}')
    if tag and 'data-lang="ja"' not in tag.group(0):
        warns.append('기본 언어가 ja 가 아님 — 일본 기업 대상이면 data-lang="ja"')
    inlined = 'FLYING JAPAN 제안서 디자인 엔진' in html
    if not inlined and ('core/deck.css' not in html or 'core/deck.js' not in html):
        errs.append('core/deck.css · core/deck.js 링크 없음 (디자인 엔진을 반드시 사용)')
    if re.search(r'fonts\.googleapis|@import', html):
        errs.append('외부 웹폰트/ @import 사용 금지 (Pretendard·Pretendard JP·Outfit 만 사용)')

    custom = p.parent / 'custom.css'
    if custom.exists():
        c = custom.read_text(encoding='utf-8')
        for m in re.finditer(r'font-size:\s*([\d.]+)px', c):
            if float(m.group(1)) < 16:
                warns.append(f'custom.css 16px 미만 글자: {m.group(0)} (모바일 전용 규칙이면 11px 이상인지 확인)')
        for m in re.finditer(r'#[0-9a-fA-F]{3,6}\b', c):
            if m.group(0).lower() not in PALETTE:
                warns.append(f'custom.css 팔레트 밖 색상: {m.group(0)}')
        if 'gradient' in c:
            warns.append('custom.css 그라데이션 사용 — 디자인 시스템은 단색만 사용')
        if re.search(r'font-family', c):
            warns.append('custom.css 에서 font-family 지정 — var(--sans-ko)/var(--sans-ja)/var(--num) 외 금지')

    for im in re.findall(r'<img[^>]*src="([^"]+)"', html):
        if im.startswith('data:'):
            continue
        f = (p.parent / im)
        if f.exists() and f.stat().st_size > 1024 * 1024:
            warns.append(f'큰 이미지 {im} {f.stat().st_size/1024/1024:.1f}MB — 1400px·JPEG 품질 80 권장')

    nk, nj = len(re.findall(r'<k>', html)), len(re.findall(r'<j>', html))
    if nk != nj:
        warns.append(f'<k> {nk}개 / <j> {nj}개 — 언어 짝이 맞지 않는 곳이 있음')

    for e in errs:
        print('ERROR', e)
    for w in warns:
        print('WARN ', w)
    print(f'결과: ERROR {len(errs)} · WARN {len(warns)}')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    main(Path(sys.argv[1]))
