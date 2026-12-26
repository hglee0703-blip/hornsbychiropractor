#!/usr/bin/env bash
# Draws the pictures and films of the walk on the directions pages. See README.md for the steps and how long they take.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
PY=${PYTHON:-python3}
export WORK=${WORK:-$PWD/work}

draw() { # paving, sky, posters, cars and trees; the signs come from data/tex
  mkdir -p "$WORK/tex"
  cp data/tex/*.png "$WORK/tex/"
  for name in foot red plaza brick mosaic tile; do "$PY" textures.py "$name"; done
  "$PY" clouds.py
  "$PY" art.py
  "$PY" cars.py
  for name in t0 t1 t2 t3 b0 b1; do "$PY" trees.py "$name"; done
}

scene() { # the street, and its model seen from above; whatever was drawn from an older scene goes
  PLAZA=0 "$PY" build.py # the model from above shows the walk alone
  "$PY" diorama.py
  "$PY" build.py
  rm -rf "$WORK"/{stills,keys,dist,film}
}

look() { # look N: a small quick picture of stop N, to check a change
  "$PY" render.py 900 600 12 "look=stop:$1"
  echo "$WORK/out/look.png"
}

photos() {
  "$PY" stills.py photo 2074 1383 20 "$@"
  for stop in "$@"; do QP=$([ "$stop" = 2 ] && echo 66 || echo 74) "$PY" finish.py photos "$stop"; done
}

arounds() {
  "$PY" stills.py around 4096 1411 8 "$@"
  QA=60 QS=60 "$PY" finish.py arounds "$@"
}

films() { # film N runs from stop N to stop N+1; its first and last frames are the photos of those stops
  for leg in "$@"; do
    for stop in "$leg" $((leg + 1)); do [ -f "$WORK/stills/photo$stop.png" ] || photos "$stop"; done
    letters=abcdefg
    "$PY" keys.py 8 "${letters:leg-1:1}"
    [ "$leg" != 6 ] || "$PY" doorframes.py 10
    "$PY" compose.py $((leg - 1)) 1 4
    "$PY" checkfilm.py "$leg"
    "$PY" encode.py "$leg" 30
  done
}

maps() { # the two pictures from above, and directions-map.js with the places of the route and the numbers
  "$PY" mapdata.py | grep orbit: | while read -r name camera width height; do
    BLEND=$WORK/diorama.blend "$PY" render.py "$width" "$height" 18 "map-$name=$camera" < /dev/null
    "$PY" finish.py "map-$name" "$WORK/out/map-$name.png"
  done
}

publish() { cp -v "$WORK"/final/* ../../assets/route/; }

all() {
  draw
  scene
  photos 1 2 3 4 5 6 7 8
  arounds 1 2 3 4 5 6 7 8
  films 1 2 3 4 5 6 7
  maps
}

"$@"
