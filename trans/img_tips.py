# -*- coding: utf-8 -*-
# 프로팁 카드 (UI/tip_N.tpl, 218x301). 본문 마크업: {강조} , [n] = 원본 아이콘 n번
import re
import numpy as np
from PIL import Image
import imgtext as T

BODY = (66, 72, 72, 255)
KEY = (36, 126, 140, 255)


def card(n, i, sub, body, icons=()):
    def fn(img):
        orig = img.copy()
        # 머리글 PROTIP
        hdr = (44, 5, 176, 34)
        a = np.asarray(orig).astype(int)
        reg = a[hdr[1]:hdr[3], hdr[0]:hdr[2]]
        lum = reg[..., :3].sum(-1)
        col = tuple(int(v) for v in np.median(reg[lum > np.percentile(lum, 90)], 0))
        T.clear(img, hdr, None, 'h')
        T.draw(img, (46, 5, 174, 34), '프로팁', fn='h', shear=-0.22, color=col, maxsize=24, align='r')
        # 부제 띠
        band = (12, 133, 209, 165)
        reg = a[band[1]:band[3], band[0]:band[2]]
        lum = reg[..., :3].sum(-1)
        scol = tuple(int(v) for v in np.median(reg[lum < np.percentile(lum, 8)], 0))
        T.clear(img, band, None, 'h')
        T.draw(img, (14, 135, 206, 164), sub, fn='h', shear=-0.22, color=scol, maxsize=15, lh=1.0)
        # 본문
        bgc = tuple(int(v) for v in np.median(a[270:290, 20:200].reshape(-1, 4), 0))
        crops = [orig.crop(b) for b in icons]
        T.clear(img, (7, 168, 211, 293), bgc, 'fill')
        size = 15
        f = T.font('b', size)
        y = 184
        for line in body.split('\n'):
            toks = re.findall(r'\{[^}]*\}|\[\d\]|[^{\[]+', line)
            # 줄 너비 계산 (아이콘만 있는 줄은 가운데)
            only_icon = all(t.startswith('[') for t in toks)
            x = 17
            if only_icon:
                w = sum(crops[int(t[1])].width + 4 for t in toks)
                x = (218 - w) // 2
            for t in toks:
                if t.startswith('['):
                    c = crops[int(t[1])]
                    img.alpha_composite(c, (int(x) + 1, int(y - c.height / 2)))
                    x += c.width + 1
                    continue
                color = KEY if t.startswith('{') else BODY
                s = t.strip('{}')
                T.draw(img, (int(x), int(y - 11), 218, int(y + 11)), s, fn='b', size=size, color=color, align='l', fit=False)
                x += f.getlength(s)
            if only_icon:
                y += max(c.height for c in crops) + 2
            else:
                y += 21.5
        return img
    return dict(f='UI/tip_%d.tpl' % n, i=i, fn=fn)


L1 = (85, 193, 128, 219)
SPECS = [
    card(1, 1, '웅크려서 가속\n1/2', '{L 버튼}[0]을\n누르고 있으면 몸을\n웅크립니다.', [L1]),
    card(1, 2, '웅크려서 가속\n2/2', '웅크리면 {최고 속도}가\n올라가지만 {회전}하기는\n더 어려워집니다.'),
    card(2, 1, '점프\n1/3', '점프를 활용해 결승점까지\n더 빠른 길을 찾으세요.'),
    card(2, 2, '점프\n2/3', '{A 버튼}[0]을\n누르고 있으면\n{점프 미터}가 충전됩니다.', [(90, 192, 118, 216)]),
    card(2, 3, '점프\n3/3', '{점프 미터}가 최대일 때\n{A 버튼}을 {떼면}\n가장 높이 점프합니다.'),
    card(3, 1, '퍼펙트 착지\n1/2', '착지할 때 넘어지지\n않으려면 착지 직전에\n{L 버튼}[0]을\n누르세요.', [(92, 215, 138, 240)]),
    card(3, 2, '퍼펙트 착지\n2/2', '제대로 해내면\n보드가 반짝이며\n퍼펙트 착지를\n알려 줍니다!'),
    card(4, 1, '오프 밸런스\n1/3', '{오프 밸런스}는 캐릭터가\n넘어지기 직전에\n균형을 되찾을 수 있는\n기회입니다.'),
    card(4, 2, '오프 밸런스\n2/3', '{컨트롤 스틱}을 돌려서\n균형을 되찾으세요.\n[0]', [(88, 216, 130, 260)]),
    card(4, 3, '오프 밸런스\n3/3', '재빨리 해내면\n미터가 비워지고\n원래 상태로\n돌아옵니다!'),
    card(5, 1, '그라인드\n1/3', '레일 같은 물체 위에서\n{그라인드}하면 속도가\n오르고 {파워 미터}가\n채워집니다.'),
    card(5, 2, '그라인드\n2/3', '{L 버튼}[0]을\n누르면 레일에 더 쉽게\n착지하거나 올라탈 수\n있습니다.', [(114, 215, 160, 240)]),
    card(5, 3, '그라인드\n3/3', '그라인드 중에는\n{컨트롤 스틱}으로\n{밸런스 미터}를\n가운데로 유지하세요.'),
    card(6, 1, '그랩\n1/2', '공중에서\n[0], [1], [2] 중 하나를\n누르면 보드를\n잡을 수 있습니다.', [(15, 219, 38, 243), (56, 217, 91, 241), (134, 214, 157, 245)]),
    card(6, 2, '그랩\n2/2', '그랩과 스핀을 조합하면\n추가 점수를 얻습니다!'),
    card(7, 1, '스핀\n1/3', '공중에서\n{R 버튼}[0]과\n아무 방향이나 누르면\n스핀할 수 있습니다.', [(94, 235, 138, 263)]),
    card(7, 2, '스핀\n2/3', '{컨트롤 스틱}을 돌리면\n더 빨리 스핀합니다!\n[0]', [(88, 220, 130, 261)]),
    card(7, 3, '스핀\n3/3', '스핀과 그랩을 조합해\n최고 점수를 노리세요!'),
    card(8, 1, '파워\n1/2', '스핀과 그랩을 성공시켜\n{파워 미터}를\n채우세요!'),
    card(8, 2, '파워\n2/2', '미터가 가득 차면\n상대에게 부딪혀\n넘어뜨릴 수 있습니다!'),
    card(9, 1, '트릭 콤보\n1/4', '{트릭 어택}에서는\n여러 {그랩}을 이어서\n{콤보}로 만들면 큰\n보너스 점수를 얻습니다!'),
    card(9, 2, '트릭 콤보\n2/4', '먼저 {점프 미터}를\n가득 채워 점프한 다음\n첫 번째 {그랩}을 하세요.'),
    card(9, 3, '트릭 콤보\n3/4', '그랩을 풀면 캐릭터가\n{반짝입니다}.\n{반짝이는 동안} 다음\n그랩을 하면 콤보가\n됩니다!'),
    card(9, 4, '트릭 콤보\n4/4', '여러 그랩을 계속\n이어서 엄청난\n콤보 점수를 노리세요!!'),
]
