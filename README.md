# 슈퍼로봇대전 컴플리트 박스 디스크 2 (PS1) 비공식 한글패치

PS1 일본판 **スーパーロボット大戦 コンプリートボックス 디스크 2 「History of Super Robot Wars」 (SLPS-02071)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

디스크 1(제2차·제3차·EX 본편) 한글패치는 [srwcb-korean-patch](https://github.com/snake759494/srwcb-korean-patch)에 있습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『슈퍼로봇대전 컴플리트 박스』는 반프레스토가 1999년에 낸 PS1용 합본으로, 디스크 1에는 리메이크된 제2차·제3차·EX가, 디스크 2 「History of Super Robot Wars」에는 세 작품의 자료집이 들어 있습니다. 등장 로봇·캐릭터 도감, 라 기아스 설정 자료, 시나리오 플로차트, 오리지널 무비와 예고편, 2D·3D 갤러리, 노래방, 그리고 직접 키운 부대나 친구의 데이터로 대전하는 **버추얼 스타디움**을 즐길 수 있습니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 `.bin`/`.cue`** (데이터 트랙 1개, MODE2/2352)를 준비합니다. (CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Super Robot Taisen - Complete Box (Japan) (Disc 2) (History of Super Robot Wars).bin'`
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 BIN, Output File = 새 파일명)
   - 명령줄:
     ```
     xdelta3 -d -s "Super Robot Taisen - Complete Box (Japan) (Disc 2) (History of Super Robot Wars).bin" SRWCB_Disc2_KO_v1.0.xdelta "Super Robot Taisen - Complete Box (Korean) (Disc 2) (History of Super Robot Wars).bin"
     ```
3. 원본 `.cue` 를 복사해 이름을 바꾸고 `FILE "..."` 줄을 새 `.bin` 파일명으로 고칩니다.
4. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터나 ODE 장치에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 BIN 크기 | 642,105,408 바이트 |
| 원본 BIN MD5 | `7cbfbaa2543d425e08ad649494714f3f` |
| 원본 BIN SHA-1 | `65ffad2101381dbc4821ef1d152029e99d9f0996` |
| xdelta 크기 | 25,614,084 바이트 |
| xdelta SHA-256 | `cbe647f70c6965348c97a482932e375a739f89664eb83bbe5715bdb1a45e2061` |
| 결과 BIN 크기 | 656,175,072 바이트 |
| 결과 BIN MD5 | `46608b05bc6d6dd407ca06354e6df91f` |
| 결과 BIN SHA-256 | `912ce664e21385716233b0fa6e6d95dfbcf13fc8b8826831ce67be5ab52c9af6` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 글꼴과 문자열 배치가 달라 글자가 깨집니다. 메모리 카드 세이브는 그대로 쓸 수 있습니다.
- xdelta는 압축하지 않은 형식이라 파일이 큽니다.

## 한글화 내용
- 로봇 대도감·캐릭터 사전·라 기아스 설정 자료 본문 전체 직접 번역 (인물 282·로봇 264·설정 148·무기 451·이름 1,430·메뉴 816항목)
- 메인 메뉴, 각 작품 정보(시스템 설명·발매일·기종), 옵션, 사운드·노래방 메뉴, 종료 확인창, 시스템 설정
- 버추얼 스타디움: 부대 편성, 출격 선택, 맵 명령, 유닛 능력·무기 성능, 정신기 검색, 승리·패배 조건
- 시나리오 플로차트: 제2차 26화, 제3차 62화, EX 마사키·류네·슈우의 장 전 화의 제목과 제목 배너·조작 안내
- 2D 갤러리 이름표 약 110장, SD 로봇 도감 이름표, 스태프 롤, 맵 선택판, 예고편 제목 배너, 갤러리 조작 안내
- 예고편 동영상 3편 한글 자막, 타이틀 로고 위 작은 「슈퍼로봇대전의 역사」 표기
- 그림 글자는 원본 글자의 위치·높이·폭을 픽셀 단위로 재서 그 자리에 맞춰 다시 그렸습니다.
- 글꼴: 나눔스퀘어 네오(메뉴·이름표·자막), 서울한강체(명조 계열 그림 글자), 갈무리11(아주 작은 글자)

## 그대로 둔 것
- 저작권 표기(© 葦プロ 등), 원래 영문인 그래픽(MAIN MENU, PRESS START BUTTON 등)
- 예고편·오리지널 무비 속 게임 화면 자체(원작 게임 화면의 일본어), 음성·음악

## 검증 범위
mednafen PSX 코어에서 타이틀, 메인 메뉴, 제2차·제3차·EX 정보 화면과 플로차트(첫 화면), 옵션, 로봇 대도감, 캐릭터 사전, 2D 갤러리, 버추얼 스타디움 설정·출격 선택·맵 명령·유닛 능력·무기 화면, 예고편 자막을 직접 확인했습니다. 모든 항목을 하나하나 열어 보지는 않았으니, 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.png) | ![시스템 설명](docs/images/03_system.png) |
| ![제2차 플로차트](docs/images/04_flow2.png) | ![EX 플로차트](docs/images/05_flowex.png) |
| ![옵션](docs/images/06_options.png) | ![2D 갤러리](docs/images/07_gallery.png) |
| ![로봇 대도감](docs/images/08_robot.png) | ![캐릭터 사전](docs/images/09_chara.png) |
| ![버추얼 스타디움](docs/images/10_stadium.png) | ![출격 선택](docs/images/11_sortie.png) |
| ![맵 명령](docs/images/12_map.png) | ![유닛 능력](docs/images/13_status.png) |
| ![무기 성능](docs/images/14_weapon.png) | ![동영상 자막](docs/images/15_movie_sub.png) |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
