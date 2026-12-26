# 길찾기 페이지의 3D 그림 원본

길찾기 페이지에서 분수대부터 클리닉까지 걸어오는 그림과 영상(`assets/route/`)을 만드는 파일입니다.
간판이나 문이 바뀌면 여기서 고친 뒤, 바뀐 곳만 다시 그립니다.

거리와 물건은 모두 코드로 그렸고 사진은 쓰지 않았습니다. 이 폴더는 홈페이지에 올라가지 않습니다.
다만 GitHub 저장소가 공개라서 저장소에서는 누구나 볼 수 있습니다.

## 준비

Linux와 Python 3.13이 필요하고, 그래픽 카드는 없어도 됩니다. 설치에 약 1.4GB, 작업 파일에 약 3GB를 씁니다.

```bash
sudo apt install ffmpeg fonts-inter
python3.13 -m venv venv
venv/bin/pip install -r requirements.txt   # Blender도 함께 설치됩니다
export PYTHON=$PWD/venv/bin/python
```

## 다시 그리는 순서

만든 파일은 모두 `work/`에 생기고 Git에는 올라가지 않습니다. 시간은 4코어 컴퓨터 기준입니다.

| 명령 | 하는 일 | 걸리는 시간 |
|---|---|---|
| `./make.sh draw` | 바닥 무늬, 구름, 포스터, 자동차, 나무 | 2분 |
| `./make.sh scene` | 거리 장면 `work/scene.blend` | 10초 |
| `./make.sh look 5` | 5번 지점을 작게 그려 확인 (`work/out/look.png`) | 20초 |
| `./make.sh photos 5` | 5번 지점의 그림 | 지점마다 1~7분 |
| `./make.sh arounds 5` | 5번 지점에서 둘러보는 그림 | 지점마다 2~4분 |
| `./make.sh films 4 5` | 4→5번, 5→6번으로 걷는 영상 | 영상마다 7~33분 |
| `./make.sh maps` | 위에서 본 지도 두 장, `directions-map.js` | 2분 |
| `./make.sh publish` | 완성된 파일을 `assets/route/`로 복사 | |

처음에는 `draw`와 `scene`을 먼저 실행합니다. 전부 다시 그리는 `./make.sh all`은 약 3시간 걸립니다.

- 어떤 지점의 모습이 바뀌면 그 지점의 그림 두 가지와 앞뒤 영상을 함께 다시 그려야 이어집니다.
  예를 들어 5번이 바뀌면 `photos 5`, `arounds 5`, `films 4 5`입니다.
- `scene`을 다시 실행하면 이전 장면으로 그린 중간 파일을 지웁니다. `work/final/`과 `assets/route/`는 그대로 둡니다.
- `films`는 중간에 멈춰도 다시 실행하면 이어서 그립니다.

## 무엇을 고치려면 어디를 보나

| 바꿀 것 | 파일 |
|---|---|
| 가게 간판, 광고판, 금연 표시 | `data/tex/m3_ffffff.png` |
| West Entrance, East Entrance 글자 | `data/tex/m18_ffffff.png`, `data/tex/m21_ffffff.png` |
| 창문 포스터, 클리닉 문의 로고, PULL, 초록 체크와 빨간 X | `art.py` |
| 출입문, 가게 안, 클리닉 입구, 바닥 화살표 | `more.py` |
| 분수, 자동차, 나무 | `fountain.py`, `cars.py`, `trees.py` |
| 분수대 둘레 건물(은행, 웨스트필드, 돔 건물, 광장 거리) | `plaza.py`, 그 간판과 현수막은 `art.py` 끝부분 |
| 자동차를 세워 둔 자리 | `build.py`의 `CARS` |
| 벽과 바닥의 색과 재질 | `build.py`의 `reg(...)` 목록, `mats.py`, `textures.py` |
| 해, 하늘, 구름 | `build.py` 끝부분, `skymix.py`, `clouds.py` |
| 걷는 속도와 보는 방향 | `walk.py` |
| 위에서 본 모형과 번호 위치 | `diorama.py`, `frame.py`, `mapdata.py` |
| 전체 색감 | `grade.py` |

건물과 길의 기본 모양은 `data/world.json.xz`와 `data/world.bin.xz`에 있습니다. 브라우저에서 바로 돌아가던
첫 3D 버전(커밋 `7a7569d`)에서 `export-web-model.js`로 뽑은 것입니다. `build.py`의 `RULES`가 그중 일부를
빼거나 재질을 바꾸고, `more.py`가 새로 만든 부분을 더합니다. 분수대 둘레는 `plaza.py`가 첫 버전의 임시 건물을 치우고
스트리트뷰로 확인한 실제 배치대로 새로 짓습니다. 위에서 본 지도는 걷는 길만 보여 주므로 이 건물들 없이 만듭니다(`PLAZA=0`).

`work/scene.blend`는 Blender에서 열어 직접 고쳐도 됩니다. 무늬 그림이 `work/tex/`에 있으니 `work/` 안에서 열어야 하고,
`./make.sh scene`을 다시 실행하면 그 파일을 새로 씁니다.
