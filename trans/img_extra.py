# -*- coding: utf-8 -*-
# 전수 검사에서 찾은 미번역 이미지: 보드 아이콘 「BOARD」, 챌린지 티켓, 고스트 라벨, 메모리 카드 아이콘, 뮤직 플레이어
W = (255, 255, 255, 255)
STRIP = (49, 60, 69, 255)


def E(f, i, **kw):
    d = dict(f=f, i=i); d.update(kw); return d


SPECS = []
# 보드 선택 아이콘 아래 띠 (원본 글자 y103-119, x12-118)
for i in [53, 54, 55, 56, 57, 58, 59, 60, 95, 96, 97, 98, 99, 100, 101, 102, 137, 138, 139, 140, 271, 272, 273, 274]:
    SPECS.append(E('UI/ui.tpl', i, clear=[(3, 100, 125, 124, STRIP)],
                   parts=[dict(box=(6, 101, 122, 123), text='보드', font='h', shear=-0.2, color=W, bg=STRIP)]))

# 챌린지 티켓: CHALLENGE(y61-72) / MATCH RACE
TK = (194, 188, 166, 255)
BK = (0, 0, 0, 255)
TICKETS = [
    # i, MATCH RACE 지우기 영역, 그리기 박스
    (34, [(42, 189, 87, 200, BK), (46, 203, 82, 214, BK)], (41, 188, 88, 215)),
    (35, [(78, 188, 117, 192, BK), (73, 192, 117, 199, BK), (78, 202, 113, 213, BK)], (77, 187, 117, 214)),
    (36, [(40, 194, 90, 223, 'hi')], (40, 194, 90, 223)),
    (37, [(40, 190, 90, 220, 'hi')], (40, 190, 90, 220)),
]
for i, mc, mb in TICKETS:
    bgc = (197, 189, 172, 255) if i == 35 else TK
    SPECS.append(E('UI/ui3d.tpl', i, clear=[(8, 59, 120, 75, bgc)] + mc,
                   parts=[dict(box=(9, 60, 119, 74), text='챌린지', font='h', color=W, bg=bgc),
                          dict(box=mb, text='매치\n레이스', font='h', lh=1.1, **({'bg': BK} if i in (34, 35) else {}))]))

# 고스트 라벨 (빨간 구슬 위)
SPECS.append(E('UI/ui.tpl', 180, clear=[(1, 8, 71, 26, 'hi')],
               parts=[dict(box=(2, 8, 70, 26), text='고스트', font='h', shear=-0.2, color=W, stroke=1, stroke_color=(70, 20, 10, 255), nofit=True, maxsize=15)]))

# 메모리 카드 파일 아이콘
MC = 'MEMCARD/memcard_english.tpl'
for i, head, hb, blk in [(136, '고스트', (32, 2, 99, 30), '2블록'), (137, '리플레이', (32, 2, 99, 30), '5블록'),
                          (138, '손상됨', (1, 2, 99, 30), '2블록'), (139, '손상됨', (1, 2, 99, 30), '5블록')]:
    SPECS.append(E(MC, i, clear=[hb + ('hm',), (2, 35, 98, 52, 'hi')],
                   parts=[dict(box=hb, text=head, font='b', color=W), dict(box=(2, 35, 98, 52), text=blk, font='b', color=W)]))

# 뮤직 플레이어 하단 문구
SPECS.append(E('loadScr/mp3.tpl', 1, clear=[(126, 99, 240, 111, 'hm')],
               parts=[dict(box=(127, 99, 239, 111), text='개인용 뮤직 플레이어', font='g7', align='r', color=(205, 210, 215, 255), nofit=True, size=8)]))
