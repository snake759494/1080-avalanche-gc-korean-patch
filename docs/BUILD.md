# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow numpy capstone`
- Git for Windows의 bash
- Dolphin의 `DolphinTool.exe`, [Wiimms ISO Tools](https://wit.wiimm.de/)의 `wit.exe` (`tools/wit/`에 둡니다)
- 원본 북미판 GTEE01 디스크(RVZ 또는 ISO). ISO로 바꿨을 때 MD5가 README 표의 값이어야 합니다.
- 글꼴(`docs/FONT_CREDITS.md`): 나눔스퀘어네오 5종은 저장소 최상위, 갈무리는 `tools/fonts/`에 둡니다.
- (배포 파일을 만들 때) xdelta3

## 순서

저장소 최상위에서 실행합니다. 작업 폴더는 `work/`입니다.

```bash
mkdir -p work
DolphinTool.exe convert -i '1080 Avalanche (USA).rvz' -o work/original.iso -f iso
tools/wit/wit.exe extract work/original.iso work/orig --psel=DATA
```

`work/orig/P-GTEE/` 아래에 `sys/`, `files/`가 생깁니다(경로가 다르면 `tools/py/build.py`의 `ORIG`를 맞춥니다).

```bash
python tools/py/build.py --iso      # work/patch/ 생성 + '1080 Avalanche (Korean).iso'
python tools/py/build.py --novideo  # 동영상 재인코딩을 건너뛴 빠른 빌드(ISO 없음)
```

그림 글자 미리보기(원본·결과 나란히):

```bash
python tools/py/images.py preview.png            # 전체
python tools/py/images.py preview.png UI/ui.tpl  # 일부만
```

배포 파일(압축 없음):

```bash
xdelta3 -e -f -0 -S none -s work/original.iso '1080 Avalanche (Korean).iso' 1080_Avalanche_GC_KO_v1.6.xdelta
```

결과 ISO의 해시가 README 표와 같으면 정상입니다.
