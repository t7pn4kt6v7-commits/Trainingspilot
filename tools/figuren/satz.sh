D=0,45,90,270,315; RUN=run0,run1,run2,run3,run4,run5,run6,run7; ST=steh,schuss,ausholen,abwehr,jubel
j(){ OMP_NUM_THREADS=1 /tmp/bv/bin/python spieler.py "$@" >/dev/null 2>&1; }
A='{"haircol":"3A2616","age":0.22}'; B='{"girl":true,"hair":"ponytail01","age":0.22,"haircol":"2B1B12","skin":"E0AE8C"}'
C='{"girl":true,"hair":"ponytail01","age":0.22,"haircol":"C49A5A","skin":"E3B395"}'; E2='{"hair":"short04","age":0.22,"haircol":"15100D","skin":"7A4B30"}'
(j sx/1 b $ST,$RUN $D 320 14 "$A"; j sx/2 r $ST,$RUN $D 320 14 "$E2") &
(j sx/2 b $ST,$RUN $D 320 14 "$B"; j sx/1 y tw,steh,jubel,schuss,$RUN $D 320 14 "$A") &
(j sx/1 r $ST,$RUN $D 320 14 "$C"; j sx/1 t trainer,run0,jubel $D 320 14 '{"haircol":"4A4038"}') &
j sx/1 w $ST,$RUN $D 320 14 '{"haircol":"6B4526","age":0.22,"hair":"short04"}' &
wait
