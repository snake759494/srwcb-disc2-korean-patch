# 직접 빌드하기

## 준비물
- 원본 디스크 이미지 (README의 해시와 일치), 저장소 폴더에 `Super Robot Taisen - Complete Box (Japan) (Disc 2) (History of Super Robot Wars).bin` / `.cue`
- 디스크 1 한글패치 빌드 결과에서 꺼낸 `work/d1k/C_SMAP.BIN`, `EFFECT.BIN`, `BMESS*.BIN` (디스크 2와 같은 파일이며, 메뉴·전투 메시지 그림을 공유)
- Python 3.12 이상, `pip install pillow numpy opencv-python`
- 글꼴: `docs/FONT_CREDITS.md` 참고
- 번역 대본 `work/tr/*.json`, `work/tr/extra/*.json`, 원문 목록 `work/src/*.json` (저장소 미포함)
- `tools/help_pal.npy` — 갤러리 조작 안내 그림의 256색 CLUT(VRAM 0,497). 게임 데이터라 저장소 미포함, 에뮬레이터 상태저장에서 `tools/vram.py`로 꺼냅니다.

## 순서
1. 파일 추출: `python tools/extract.py` — `work/ex` 생성
2. 그림 글자: `python tools/cs_build.py` — C_SMAP 안의 메뉴(`g_menu`)·종료창(`g_misc`)·갤러리 이름표(`g_gallery`)·플로차트(`g_flow`)·이름판·스태프 롤·맵 선택·예고편 배너(`g_plates`)·갤러리 조작 안내(`g_help`)를 다시 그림
3. 빌드: `python tools/build.py` — 실행 파일·VM 스크립트·HISTORY 자료(인물·로봇·무기·설정)·노래방·버추얼 스타디움 문자열을 넣고, 동영상 12~14번에 자막(`movsub.py`)을 입힘. `MOVSUB=0`이면 자막 단계를 건너뜁니다.
4. xdelta: `xdelta3 -0 -e -f -s 원본.bin 결과.bin 패치.xdelta`

## 검수 도구
- `tools/host.py` — 헤드리스 libretro(mednafen PSX) 호스트
- `tools/boot.py`, `tools/go.py`, `tools/t.py` — 부팅·버튼 입력·스크린샷·상태저장
- `tools/vram.py`, `tools/tim.py`, `tools/fitx.py` — VRAM·TIM 추출, 원본 글자 잉크 측정
