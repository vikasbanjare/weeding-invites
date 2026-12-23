# renders every key view for one format, scene by scene; finished keys are skipped, so it can be restarted
SP=$1; V=$2; cd $SP; step(){ python3 -c "print(','.join(map(str,range(0,$1+1,$2))))"; }
for s in river ${3:-baba card jait mahal}; do case $s in baba) k=$(step 240 24); n=56;; river) k=0,30,60,90,120,10,20,45; n=56;; seven) k=$(step 24 24); n=64;; jnight) k=$(step 48 24); n=48;; card) k=$(step 210 21); n=64;; jait) k=$(step 210 21); n=48;; mahal) k=$(step 210 21); n=56;; esac
RES=100 SPP=$n TH=${TH:-4} ml/mm/envs/t/bin/python $(dirname $(readlink -f $0))/scenes.py $SP/bl $SP/k/$s-$V $V $s $k 2>&1 | grep --line-buffered -E "^KEY|Error|line " >> $SP/k/log-$V.txt; done; echo DONE $V >> $SP/k/log-$V.txt
