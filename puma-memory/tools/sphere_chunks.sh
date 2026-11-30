S=/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad; C=$S/puma-kb/production/esfera/chunks_v2; mkdir -p $C; cd $S/tools
# chunks of 400 frames for 0-800 (done), then 200 (the middle of the opening needs more memory per frame); each chunk must have exactly its frame count
N=2352; : > $C/list.txt
STARTS="$(seq 0 200 $((N-1)) | tr "\n" " ")"; set -- $STARTS $N
while [ $# -gt 1 ]; do a=$1; b=$2; shift; [ -n "$STOP" ] && [ $a -ge $STOP ] && { echo "STOPPED_AT $a"; exit 0; }; f=$C/c_$(printf %04d $a)_$(printf %04d $b).mp4
  n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f 2>/dev/null)
  [ "$n" = "$((b-a))" ] || $S/venv/bin/python sphere_chunk.py $a $b $f || { echo "FAIL $a"; exit 1; }
  n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f 2>/dev/null); [ "$n" = "$((b-a))" ] || { echo "SHORT $a $n"; exit 1; }
  echo "file '$f'" >> $C/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $C/list.txt -i $S/sphere_audio/v3/Esfera_mezcla_v4_VOaprobada.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest /home/user/slimmed-down/review_nov28/masters_4k/Esfera_apertura_2688x1296.mp4 && echo CONCAT_OK
