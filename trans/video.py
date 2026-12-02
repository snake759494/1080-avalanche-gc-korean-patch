# -*- coding: utf-8 -*-
# 동영상 자막 (프레임 범위, 문구). 노래 가사는 저작권 문제로 넣지 않고 곡 정보만 표시
import numpy as np
from PIL import Image
import imgtext as T

VIDEOS = {
    # 오프닝(어트랙트) 영상 끝 로고 아래에 한글 제목
    '1080Data/e3movie.thp': [(3785, 3921, '1080° 아발란체', 'logo')],
    # 뮤직비디오 첫머리에 곡 정보
    '1080Data/choke-video.thp': [(45, 255, '카터라이즈 「Choke」\n뮤직비디오', 'sub')],
}


def render(im, text, kind, i, a, b):
    im = im.convert('RGBA')
    arr = np.asarray(im.convert('L'))
    if kind == 'logo':
        alpha = min(1.0, arr.mean() / 22.0)
        box, size = (130, 372, 640, 412), 28
    else:
        fade = 15
        alpha = min(1.0, (i - a) / fade, (b - i) / fade)
        box, size = (0, 424, 640, 470), 22
    if alpha <= 0.02:
        return None
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    T.draw(layer, box, text, fn='b', size=size, color=(255, 255, 255, 255), stroke=2,
           stroke_color=(0, 0, 0, 255), lh=1.3, fit=False)
    if alpha < 1:
        la = np.asarray(layer).copy(); la[..., 3] = (la[..., 3] * alpha).astype('uint8')
        layer = Image.fromarray(la, 'RGBA')
    im.alpha_composite(layer)
    return im.convert('RGB')


def frame_fn(name):
    lst = VIDEOS[name]

    def fn(i, im):
        for a, b, text, kind in lst:
            if a <= i < b:
                return render(im, text, kind, i, a, b)
        return None
    return fn
