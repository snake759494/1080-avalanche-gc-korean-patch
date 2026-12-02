# 1080° 아발란체 게임큐브 한글패치

게임큐브 북미판 **1080° Avalanche (GTEE01)**용 비공식 한국어 패치입니다. 다음 항목을 한국어로 바꿨습니다.

- **화면 문구:** 메인 메뉴, 모드 설명, 캐릭터·보드·난이도·코스·챌린지 선택, 능력치 항목, 옵션(메모장)·사운드 옵션·조작 방법, 기록 화면, 메모리 카드 메시지 전체, LAN 모드 안내·오류 등 약 420항목
- **실행 파일 문자열:** 일시정지·결과 화면의 「코스 변경」「계속하기」「리플레이 보기/저장」, 매치 번호, 해금·챌린지 패스·실격 문구 등 24개
- **게임 글꼴:** 8×8칸 ASCII 아틀라스 글꼴 엔진을 8×32칸으로 넓혀, 화면마다 필요한 한글 최대 128자를 원래 텍스처 크기 안에 넣었습니다.
- **그림 글자:** 약 300장
  - 레이스 HUD(타임·파워·데미지·라이프·코인·미스/통과·오프 밸런스 등), 카운트다운 「준비」「출발!」, 「퍼펙트 존」
  - 메뉴 제목·탭·버튼 안내 바, 모드 설명 패널, 프로팁 카드 24장, 결과 화면·「신기록!」, 로딩 화면
  - 보드 아이콘 24장, 챌린지 티켓, 고스트 라벨, 메모리 카드 아이콘, 뮤직 플레이어, 게임 오버
  - 그림 글자는 원본 글자의 위치·높이를 실측해 그 자리에 맞춰 다시 그렸습니다.
- **동영상:** 오프닝(어트랙트) 영상 끝 로고 장면에 한글 제목, 뮤직비디오 첫머리에 곡 정보 자막을 넣었습니다.
- **타이틀 로고:** 원래 로고를 가리지 않도록 아래에 작게 「1080° 아발란체」를 넣었습니다.

현재 배포판은 **v1.5 (2026-12-02)**입니다.

[패치 다운로드](https://github.com/snake759494/1080-avalanche-gc-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

![타이틀](docs/images/02_title.png)

릴리즈에 첨부한 파일은 한글패치 **1080_Avalanche_GC_KO_v1.5.xdelta** 하나입니다.

저장소에는 제작 소스와 한국어 번역만 공개합니다. 다음 파일은 넣지 않았습니다.
- 원본 디스크 이미지와 패치를 적용한 디스크 이미지
- 게임에서 추출한 파일
- 영어 원문(번역표의 키는 원문의 해시입니다)
- 글꼴 파일과 외부 실행 파일

GitHub가 자동으로 만드는 Source code ZIP/TAR는 저장소 소스를 압축한 것이며, 게임 파일이 아닙니다.

## 게임 소개 및 대상 버전

『1080° 아발란체(1080° Avalanche)』는 닌텐도 소프트웨어 테크놀로지(NST)가 개발하고 닌텐도가 2003년 게임큐브로 발매한 스노보드 레이싱 게임입니다. 닌텐도 64 『1080° 스노보딩』의 후속작으로, 눈사태·낙석이 쏟아지는 설산을 상대 라이더와 경주하는 매치 레이스, 게이트 챌린지, 타임 트라이얼, 트릭 어택, 최대 4인 대전과 LAN 대전을 지원합니다.

이 패치는 **북미판 GTEE01**에만 적용됩니다. 파일 이름보다 아래 표의 크기와 해시가 맞는지가 중요합니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 게임 ID | GTEE01 |
| 원본 형식 | 수정되지 않은 북미판 게임큐브 디스크 ISO (1,459,978,240 바이트) |
| **원본 ISO MD5** | `dd2a3befbcb26481ba5edd203e470174` |
| 원본 ISO SHA-1 | `09b059208054434df2dadf20b96292b8e11fa908` |
| 원본 ISO SHA-256 | `957bff1440e5fc7f4e2f56e834d53056aecef2493914d5babbdfc3f298a39e12` |
| (참고) RVZ로 받은 경우 RVZ MD5 | `078ed141a685e4c3066707d8098e5cfa` |
| xdelta 파일 크기 | 11,505,434 바이트 |
| xdelta SHA-256 | `ccc670cc91756fcdee0b9108b631c2c2adfb596cc5327394726a2f7fc77585ed` |
| 적용 결과 ISO 크기 | 1,459,978,240 바이트 |
| 적용 결과 ISO MD5 | `cdea05d059af3bbd4b0d3a7a54c18889` |
| 적용 결과 ISO SHA-1 | `cc3287d5816ac8f35d6282d867c5d1ea3ffa53ef` |
| 적용 결과 ISO SHA-256 | `12ae67ce4329604c5dc066cff40ce477653c67e4191f4a7dc174db03c152beb0` |

원본 게임 파일은 사용자가 직접 준비해야 합니다.

## 패치 적용 방법

### 1. RVZ를 ISO로 바꾸기

xdelta는 **압축하지 않은 ISO**에만 적용됩니다. 원본이 RVZ 등 압축 형식이면 먼저 Dolphin에서 ISO로 바꿉니다.

1. Dolphin 게임 목록에서 게임을 우클릭하고 **파일 변환**을 고릅니다.
2. 형식을 **ISO**로 정하고 변환합니다. 이때 "쓰레기 데이터 제거"는 끄세요. 켜면 해시가 달라집니다.

명령줄에서는 다음과 같이 합니다.

```powershell
.\DolphinTool.exe convert -i '.\1080 Avalanche (USA).rvz' -o '.\1080 Avalanche (USA).iso' -f iso
```

### 2. 해시 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\1080 Avalanche (USA).iso'
```

위 표와 다르면 적용을 중단하세요.

### 3. xdelta UI로 적용

1. 릴리즈에서 `1080_Avalanche_GC_KO_v1.5.xdelta`를 받습니다.
2. xdeltaUI의 **Apply Patch** 탭에서 Patch에 xdelta 파일, Source File에 원본 ISO, Output File에 새 이름(예: `1080 Avalanche (Korean).iso`)을 지정하고 **Patch!**를 누릅니다.

명령줄에서는 다음과 같이 합니다.

```powershell
.\xdelta3.exe -d -s '.\1080 Avalanche (USA).iso' '.\1080_Avalanche_GC_KO_v1.5.xdelta' '.\1080 Avalanche (Korean).iso'
```

### 4. 실행

만들어진 ISO를 Dolphin에서 실행합니다. 메모리 카드 세이브는 원본 것을 그대로 이어서 쓸 수 있습니다. 원본에서 만든 상태 저장(세이브 스테이트)은 쓰지 마세요.

## 스크린샷

| | |
| --- | --- |
| ![오프닝](docs/images/01_attract.png) | ![타이틀](docs/images/02_title.png) |
| ![메인 메뉴](docs/images/03_main_menu.png) | ![타임 트라이얼](docs/images/04_time_trial_menu.png) |
| ![캐릭터 선택](docs/images/05_character_select.png) | ![보드 선택](docs/images/06_board_select.png) |
| ![로딩](docs/images/07_loading.png) | ![레이스 HUD](docs/images/08_race_hud.png) |
| ![일시정지](docs/images/09_pause.png) | ![신기록](docs/images/10_new_record.png) |

## 번역하지 않은 부분

- 로고 그림 자체(한글 제목만 덧붙임), 「RESULTS」·체크포인트 글자 애니메이션
- 코스·캐릭터·보드 이름, 곡명(고유명사), 트릭 기술명
- 난이도 표기(NOVICE/HARD/EXPERT/EXTREME), 등수(1ST/2ND), km/h
- 뮤직비디오 노래 가사, 스태프 롤, 음성
- 보드 무늬·로고 속 글자, 「ADMIT ONE」 같은 장식 글자

## 확인 범위

Dolphin에서 타이틀·메뉴 전체, 매치 레이스·타임 트라이얼 완주(결과·신기록·이니셜 입력·저장), 게이트·트릭 결과, 일시정지·프로팁, 메모리 카드·리플레이 메뉴, 오프닝·뮤직비디오를 직접 확인했습니다. 승리 후의 해금 안내·파이널 챌린지 화면과 다인 대전·LAN은 그림 미리보기로만 확인했습니다. 실기에서는 확인하지 못했습니다.

## 폰트

나눔스퀘어네오(메뉴·메시지·HUD·그림 글자), 갈무리(아주 작은 그림 글자). 자세한 내용은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요.
