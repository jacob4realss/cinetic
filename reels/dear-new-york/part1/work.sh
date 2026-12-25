#!/bin/bash
# work.sh <wait marker>: renders "dir shot" lines from queue.txt one after another, at full quality
S=/tmp/claude-0/s/666616178676/scratchpad; cd $S
until [ -e "$1" ]; do pgrep -f "run.sh" >/dev/null || [ -e "$1" ] || sleep 30; sleep 10; done
export TH=2 OPT="max_bounces=3 denoising_prefilter=FAST denoising_quality=BALANCED"
while true; do
  L=$(flock $S/q.lock bash -c "head -n1 $S/queue.txt; sed -i 1d $S/queue.txt")
  [ -z "$L" ] && { [ -e $S/queue_end ] && break; sleep 30; continue; }
  set -- $L; echo "$(date +%T) start $1 $2" >> $S/work.log
  for try in 1 2 3; do (cd $S/$1 && nice -n 5 venv/bin/python scenes.py $2 $S/hq 720 7 1 $3 $4 >> $S/hqlog_$2.txt 2>&1) && break; echo "$(date +%T) RETRY $1 $2" >> $S/work.log; sleep 20; done
  echo "$(date +%T) end $1 $2" >> $S/work.log
done
