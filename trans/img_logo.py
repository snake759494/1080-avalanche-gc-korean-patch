# -*- coding: utf-8 -*-
# 타이틀 로고: 원본을 가리지 않게 빈 곳에 작은 한글 제목(자막처럼)
import numpy as np
from PIL import Image
import imgtext as T

W = (255, 255, 255, 255)
SUB = '1080° 아발란체'


def caption(box, size, color=W, stroke=2, scol=(10, 30, 70, 235), align='r'):
    def fn(img):
        T.draw(img, box, SUB, fn='h', size=size, color=color, align=align, stroke=stroke, stroke_color=scol, fit=False)
        return img
    return fn


def gameover(img):
    a = np.asarray(img).copy()
    a[195:252, 110:530] = (0, 0, 0, 255)
    img.paste(Image.fromarray(a, 'RGBA'))
    T.draw(img, (110, 196, 530, 250), '게임 오버', fn='h', shear=-0.25, grad=((255, 225, 225, 255), (170, 60, 60, 255)),
           stroke=2, stroke_color=(60, 0, 0, 255), color=W, maxsize=50)
    return img


SPECS = [
    dict(f='UI/ui.tpl', i=348, fn=caption((150, 172, 316, 197), 18)),
    dict(f='Misc/Credits.tpl', i=0, fn=caption((120, 146, 258, 164), 14)),
    dict(f='fade/Trans.tpl', i=6, fn=caption((96, 108, 220, 126), 13)),
    dict(f='fade/gameover.tpl', i=0, fn=gameover),
]
