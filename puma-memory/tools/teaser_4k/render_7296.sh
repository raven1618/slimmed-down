#!/bin/bash
# Dec 2: long screen = 7296x1344 (client pixel map), no drawn bands (physical die-cut frame does the masking). One render at a time.
S=/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad; P=$S/puma-kb/production; M=/home/user/slimmed-down/review_dec02/masters_7296; cd $S
export NOBANDS=1 SB_K=2 SB_OUT=7296:1344 SB_BITRATE=25M
t(){ venv/bin/python tools/$2 tools/$3.json > qc/k7296_$1.log 2>&1 && ffmpeg -nostdin -v error -y -i $P/$4/_clean_noaudio_7296x1344.mp4 -i $P/$4/_mix_pro.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest $M/$1_7296x1344.mp4 && venv/bin/python -c "import os; os.remove('$P/$4/_clean_noaudio_7296x1344.mp4')" && echo "OK $1" || { echo "FAIL $1"; tail -3 qc/k7296_$1.log; }; }
for job in "$@"; do case $job in
  andres) t Andres_Silva storyboard_v21.py cfg_v21_andres andres_silva_v21;;
  cepede) t Andres_Cepede storyboard_v24.py cfg_cepede andres_cepede_v1;;
  carolina) t Carolina_Silva storyboard_v24.py cfg_carolina carolina_silva_v1;;
  formento) t Daniel_Formento storyboard_v25.py cfg_formento daniel_formento_v1;;
  wally) t Wally_Castro storyboard_v24.py cfg_wally wally_castro_v1;;
  manuel) t Manuel_Ferreira storyboard_v26.py cfg_manuel manuel_ferreira_v1;;
  roque) t Roque_Paulo storyboard_v26.py cfg_roque_haedo roque_haedo_v1;;
  break) SB_DEST=$M/Break_loop_7296x1344.mp4 venv/bin/python tools/break_teaser.py > qc/k7296_break.log 2>&1 && echo "OK Break_loop" || echo "FAIL Break";;
esac; done
echo BATCH_DONE
