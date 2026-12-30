H=$(mktemp -d); cd $1/simulator3d; ORT=treppe ZIEL=-7.05 VON=$3 N=$4 HOME=$H timeout 280 /home/claude/werkzeug/Godot_v4.3-stable_linux.arm64 --headless --path . --fixed-fps 120 --script /home/claude/arbeit/mess/pro_land.gd -- --nur GRABEN > /tmp/$2.log 2>&1
grep "^LAND" /tmp/$2.log | awk '{l=substr($2,1,1); n[l]++; q[l]+=$8*$8; if($8<-0.04)g[l]++} END{for(l in n)printf "Paar %s %d rms %.3f kurz %d  ",l,n[l],sqrt(q[l]/n[l]),g[l]; print ""}'
grep "^GRABEN" /tmp/$2.log | awk '{n++; for(i=1;i<=NF;i++)if($i=="kipp"){s+=$(i+1);if($(i+1)>35)k++}} END{print "n",n,"gekippt",k+0,"mittel",s/n}'
