#!/usr/bin/env python3
"""FLYING 제안서 빌드 도구 (kit v2.0)

작업용 index.html(core/deck.css·deck.js·img 폴더를 링크한 상태)을
메일·GitHub·Drive 어디에 올려도 그대로 열리는 '단일 HTML 1개'로 묶는다.

  python3 tools/build.py 작업폴더/index.html 결과폴더/index.html

하는 일
  1) <link rel=stylesheet> 와 <script src> 를 파일 내용으로 바꿔 넣음
  2) <img src="img/..."> 와 CSS url() 이미지를 base64 로 바꿔 넣음
  3) 폰트(Pretendard·Pretendard JP·Outfit)를 문서에 실제로 쓰인 글자만 남겨 서브셋 후 base64 로 넣음
     → 전체 폰트 7MB 가 보통 300~600KB 로 줄어듦
필요: Python 3.9+, fonttools, brotli   (pip install fonttools brotli)
"""
import base64, mimetypes, re, subprocess, sys, tempfile
from pathlib import Path


def b64(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
    if path.suffix == '.woff2':
        mime = 'font/woff2'
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def visible_text(html: str) -> str:
    t = re.sub(r'<style.*?</style>|<script.*?</script>', ' ', html, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = (t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
    return t


def subset(font: Path, chars: str, out: Path):
    txt = out.with_suffix('.txt')
    txt.write_text(chars, encoding='utf-8')
    subprocess.run(['pyftsubset', str(font), f'--text-file={txt}', '--flavor=woff2',
                    f'--output-file={out}', '--layout-features=*', '--no-hinting'], check=True)


def main(src: Path, dst: Path, no_subset=False):
    html = src.read_text(encoding='utf-8')
    base = src.parent
    css_all, tmp = [], Path(tempfile.mkdtemp())

    # --- CSS ---
    def css_rep(m):
        href = m.group(1)
        p = (base / href).resolve()
        css = p.read_text(encoding='utf-8')
        css_dir = p.parent

        def url_rep(u):
            ref = u.group(1).strip('"\'')
            if ref.startswith('data:') or ref.startswith('http'):
                return u.group(0)
            return f'url("@@ASSET@@{(css_dir / ref).resolve()}@@")'
        css = re.sub(r'url\(([^)]+)\)', url_rep, css)
        css_all.append(css)
        return f'<style>\n{css}\n</style>'
    html = re.sub(r'<link\b(?=[^>]*\brel="stylesheet")[^>]*\bhref="([^"]+)"[^>]*/?>', css_rep, html)

    # --- JS ---
    html = re.sub(r'<script\b[^>]*\bsrc="([^"]+)"[^>]*>\s*</script>',
                  lambda m: '<script>\n' + (base / m.group(1)).read_text(encoding='utf-8') + '\n</script>', html)

    # --- images in HTML ---
    def img_rep(m):
        ref = m.group(2)
        if ref.startswith('data:') or ref.startswith('http'):
            return m.group(0)
        return f'{m.group(1)}"{b64((base / ref).resolve())}"'
    html = re.sub(r'(<img[^>]*?\ssrc=)"([^"]+)"', img_rep, html)
    html = re.sub(r'(<image[^>]*?\shref=)"([^"]+)"', img_rep, html)

    # --- fonts / CSS assets ---
    chars = ''.join(sorted(set(visible_text(html) + ''.join(chr(c) for c in range(0x20, 0x7f))
                               + '0123456789¥%·…—–→←↑↓×÷“”‘’「」『』（）、。・〜！？：；％＋－＝／【】《》〈〉■□●○◆◇▲△▼▽★☆✓✕‹›')))

    def asset_rep(m):
        p = Path(m.group(1))
        if p.suffix == '.woff2' and not no_subset:
            out = tmp / p.name
            subset(p, chars, out)
            return b64(out)
        return b64(p)
    html = re.sub(r'@@ASSET@@(.+?)@@', asset_rep, html)

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(html, encoding='utf-8')
    left = re.findall(r'(?:src|href)="(?!data:|http|#|mailto:)([^"]+\.(?:css|js|jpg|jpeg|png|webp|svg|woff2))"', html)
    print(f'완료: {dst}  ({dst.stat().st_size/1024/1024:.2f} MB)')
    if left:
        print('주의: 묶이지 않은 외부 파일 참조', sorted(set(left)))


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    main(Path(sys.argv[1]), Path(sys.argv[2]), no_subset='--no-subset' in sys.argv)
