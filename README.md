# 슈퍼로봇대전 링크배틀러 (GBC) 비공식 한글패치

게임보이 컬러 일본판 **スーパーロボット大戦 リンクバトラー (슈퍼로봇대전 링크배틀러)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『슈퍼로봇대전 링크배틀러』는 반프레스토가 1999년에 게임보이 컬러로 낸 슈퍼로봇대전 외전입니다(개발 모네기). 네트워크 대전 게임 「링크 배틀」이 유행하는 미래를 무대로, 주인공은 링크배틀러가 되어 LB센터의 공식 리그에 참가합니다. 로봇을 골라 팀을 짜고 메일로 대전 신청을 받으며, 여러 타이틀전에서 우승해 명인을 노립니다. 통신 케이블 대전도 지원합니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 롬** 을 준비합니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Super Robot Taisen - Link Battler (Japan) (SGB Enhanced) (GB Compatible).gbc'`
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 롬, Output File = 새 파일명)
   - 명령줄:
     ```
     xdelta3 -d -s "Super Robot Taisen - Link Battler (Japan) (SGB Enhanced) (GB Compatible).gbc" Super_Robot_Taisen_Link_Battler_KO_v1.0.xdelta "Super Robot Taisen - Link Battler (Korean).gbc"
     ```
3. 만들어진 `.gbc` 를 BizHawk·mGBA·SameBoy 등 GBC 에뮬레이터나 플래시 카트리지에서 실행합니다. (롬이 2MB로 늘어납니다.)

| 항목 | 값 |
| --- | --- |
| 원본 롬 크기 | 1,048,576 바이트 |
| 원본 롬 MD5 | `d710cd23e7e38023297d04e935dbebae` |
| 원본 롬 SHA-1 | `e6c715042adc4c1b52a7295e082953ada79cf95e` |
| xdelta 크기 | 119,087 바이트 |
| xdelta SHA-256 | `1940ef06ea4c2a953f632592a31653adfba4f5c6304515e09d17fff2bb8bb04c` |
| 결과 롬 크기 | 2,097,152 바이트 |
| 결과 롬 MD5 | `0a505ffd1bd702a91b22f6759d336c1c` |
| 결과 롬 SHA-256 | `612e5dca49f4570c38641a890407b659500aec8bbe9afe87f1e419d9d0f69fda` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 글꼴과 문자열 배치가 달라 글자가 깨집니다. 배터리 세이브(.sav)는 그대로 쓸 수 있습니다.
- 통신 대전은 양쪽 모두 한글판을 쓰세요.
- xdelta는 압축하지 않은 형식입니다.

## 한글화 내용
- 프롤로그, 메일, LB센터, 대전 상대 대사 등 **게임 안 대사 전체**
- HOME·시스템·팀 편성·전투 커맨드 등 메뉴와 시스템 메시지, 유닛·무기·파일럿 이름
- 그림 글자: 전투 커맨드 레이블, 타이틀전 배너 10종(스피릿츠배~명인전), 필살기 한자 컷인, 「시간초과 무승부」「서든데스」, 통신 대기 상자 등 (원본 위치·크기 측정 맞춤)
- 타이틀 로고 아래 한글 부제
- 글꼴: 갈무리7(8×8 본문), 나눔스퀘어 네오(그림 글자)

## 그대로 둔 것
- 저작권 표시 화면, 타이틀 로고 본체, 영문 그래픽(STOP·WIN·LOSE·ROUND 등)

## 검증 범위
BizHawk에서 타이틀, 프롤로그, HOME·시스템 메뉴, 메일, LB센터 등록, 팀 편성, 전투(커맨드·필살기·승패)를 확인했습니다. 일부 타이틀전 배너와 필살기 컷인, 통신 대전 화면은 게임 안에서 띄워 보지 못했습니다. 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![프롤로그](docs/images/02_prologue.png) | ![HOME](docs/images/03_home.png) |
| ![메일](docs/images/04_mail.png) | ![메시지](docs/images/05_message.png) |
| ![LB센터](docs/images/06_center.png) | |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
