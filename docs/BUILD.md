# 직접 빌드하기

## 준비물
- 원본 롬 (README의 해시와 일치), 저장소 루트에 원래 이름으로: `Super Robot Taisen - Link Battler (Japan) (SGB Enhanced) (GB Compatible).gbc`
- Python 3.12 이상, `pip install pillow numpy`
- 글꼴: `docs/FONT_CREDITS.md` 참고
- 번역 대본 `work/ko/*.txt`, `work/ko/tab_*.json` (저장소 미포함, `#Uxxxx` 키 + 번역 형식)

## 순서
1. `tools/*.py` 를 `work/` 에 복사합니다.
2. 문자열 추출: `python work/extract.py`, `python work/dumptabs.py`
3. 번역 대본을 `work/ko/` 에 같은 키로 작성
4. 빌드: `python work/build.py` (텍스트 → title → labels → gfx → month → strtabs) → `Super Robot Taisen - Link Battler (Korean).gbc`
5. xdelta: `xdelta3 -e -0 -s 원본.gbc 결과.gbc 패치.xdelta`

## 검수 도구
- `tools/play.sh` + `tools/drv.lua` — BizHawk(EmuHawk) Lua 조작 스크립트(버튼 입력·스크린샷·상태저장·메모리 추적)
- `tools/dis.py` — SM83 역어셈블, `tools/scan.py` — 압축 그래픽 전수 검사
