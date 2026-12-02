# -*- coding: utf-8 -*-
# HUD / 일시정지 / LAN 일시정지 / 결과 / 메모리 / 카운트다운 이미지 번역
W = (255, 255, 255, 255)
IT = dict(font='h', shear=-0.22)
BAR = dict(font='h', shear=-0.22, maxsize=14, color=W)
CHROME = dict(font='h', shear=-0.25, bg=(0, 0, 0, 0), grad=((255, 255, 255, 255), (80, 80, 80, 255)),
              stroke=2, stroke_color=(0, 0, 0, 255), color=W)


def E(f, i, text=None, **kw):
    d = dict(f=f, i=i); d.update(kw)
    if text is not None: d['text'] = text
    return d


def bar(f, i, items, mode='hm', cap=None):
    """items: [(clear_rect, text)] - 오른쪽 정렬(버튼 아이콘 앞). cap: 원본 대문자 높이(px)로 글자 크기 통일"""
    ex = {'cap': cap} if cap else {}
    return E(f, i, clear=[r + (mode,) for r, _ in items],
             parts=[dict(box=(r[0] + 1, r[1], r[2] - 2, r[3]), text=t, align='r', **BAR, **ex) for r, t in items])


BIG_BAR = [((40, 7, 110, 27), '선택'), ((86, 33, 136, 55), '뒤로'), ((168, 33, 241, 55), '결정')]


def alt_design(f, i, box):
    x0, y0, x1, y1 = box
    return E(f, i, clear=[(x0, y0, x1, y1, 'hi')],
             parts=[dict(box=(x0 + 1, y0 + 1, x1 - 1, y1 - 1), text='다른\n디자인\n선택', color=W, lh=1.15)])


H = 'Misc/hud.tpl'
SPECS = [
    # HUD
    E(H, 3, '미스', **CHROME), E(H, 4, '통과', **CHROME),
    E(H, 8, '타임', **IT), E(H, 14, '점수', font='gb', size=12), E(H, 15, '기록', font='h', maxsize=13),
    E(H, 29, '오프 밸런스!'), E(H, 30, '왼쪽으로 돌려라!'), E(H, 31, '오른쪽으로 돌려라!'),
    E(H, 62, '점프', **IT, stroke=1, stroke_color=(0, 0, 0, 255)),
    E(H, 74, clear=[(27, 1, 101, 16, 'hm')], parts=[dict(box=(30, 1, 100, 16), text='데미지', align='l', **BAR)]),
    E(H, 75, clear=[(26, 0, 83, 16, 'hm')], parts=[dict(box=(29, 0, 82, 16), text='라이프', align='l', **BAR)]),
    E(H, 76, clear=[(28, 14, 97, 32, 'hm')], parts=[dict(box=(31, 14, 96, 32), text='파워', align='l', **BAR)]),
    E(H, 78, clear=[(17, 0, 69, 16, 'hm')], parts=[dict(box=(20, 0, 68, 16), text='코인', align='l', **BAR)]),
    E(H, 92, '리플레이', **IT),
    E(H, 102, '시간 초과', **IT),
    E(H, 103, clear=[(0, 0, 286, 66, (0, 0, 0, 0))],
      parts=[dict(box=(4, 1, 282, 65), text='퍼펙트 존\n+1000점', lh=1.05, font='h', shear=-0.25, grad=((255, 255, 255, 255), (80, 80, 80, 255)),
                  stroke=2, stroke_color=(0, 0, 0, 255), color=W)]),
    E(H, 108, '콤보', **IT), E(H, 109, '그랩 + 그라인드', **IT), E(H, 110, '스핀 + 플립', **IT),
    E(H, 115, '위험', font='h'),
    # 일시정지
    bar('UI/pause.tpl', 3, BIG_BAR, cap=10),
    E('UI/pause.tpl', 8, '일시정지', **CHROME),
    bar('UI/pause.tpl', 10, [((18, 13, 90, 31), '선택'), ((64, 32, 113, 48), '뒤로'), ((56, 50, 132, 66), '결정')], 'h', cap=9),
    # LAN 일시정지
    bar('UI/lanpause.tpl', 1, [((47, 10, 96, 27), '이동'), ((87, 35, 136, 52), '뒤로'), ((168, 35, 238, 52), '결정')], cap=10),
    E('UI/lanpause.tpl', 6, '일시정지', **CHROME),
    bar('UI/lanpause.tpl', 7, [((42, 18, 84, 29), '이동'), ((61, 35, 104, 46), '뒤로'), ((66, 53, 123, 64), '결정')], 'h', cap=8),
    # 메모리(옵션)
    E('UI/memory.tpl', 6, clear=[(0, 0, 148, 15, (0, 0, 0, 255)), (0, 92, 148, 111, (0, 0, 0, 255)), (0, 143, 148, 161, (0, 0, 0, 255))],
      parts=[dict(box=(0, 0, 148, 13), text='배지', color=W), dict(box=(0, 94, 148, 108), text='비밀', color=W),
             dict(box=(0, 145, 148, 161), text='날짜', color=W)]),
    # 카운트다운
    E('UI/countDown.tpl', 1, '준비', **CHROME),
    # 결과 화면 공통 바
    alt_design('UI/resultstime.tpl', 44, (127, 49, 204, 106)),
]
for f, big, back in [('resultsgate', 36, 37), ('resultsmatch2', 37, 38), ('resultsmatch', 26, 27), ('resultsmp', 46, 47),
                     ('resultstime', 41, 42), ('resultstrick', 30, 31)]:
    F = 'UI/%s.tpl' % f
    SPECS.append(bar(F, big, [((40, 12, 114, 31), '선택'), ((166, 37, 239, 56), '결정')]))
    SPECS.append(E(F, back, clear=[(0, 3, 48, 22, (0, 0, 0, 0))], parts=[dict(box=(1, 3, 46, 22), text='뒤로', align='r', **BAR)]))
for _n in range(5):
    SPECS.append(E('loadScr/matchload/load_chr%d.tpl' % _n, 4, '로딩 중...', font='gb', size=12))
TA = 'UI/tip_arrows.tpl'
_ST = dict(font='h', shear=-0.2, color=W, stroke=1, stroke_color=(60, 60, 60, 255), bg=(0, 0, 0, 0))
SPECS += [
    E(TA, 1, clear=[(0, 0, 112, 40, (0, 0, 0, 0))], parts=[dict(box=(2, 2, 110, 38), text='다음\n팁', align='l', lh=1.05, **_ST)]),
    E(TA, 2, clear=[(0, 0, 113, 40, (0, 0, 0, 0))], parts=[dict(box=(2, 2, 111, 38), text='이전\n팁', align='r', lh=1.05, **_ST)]),
    bar(TA, 8, [((48, 8, 98, 27), '더 보기'), ((56, 34, 128, 53), '취소')]),
]
SPECS.append(E('UI/countDown.tpl', 5, '출발!', **CHROME))
