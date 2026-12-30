#!/bin/bash
# pv.sh Worktree Name N Stoss [ORT ZIEL VON]
H=$(mktemp -d); cd $1/simulator3d; STOSS=$4 ORT=${5:-treppe} ZIEL=${6:--7.05} VON=${7:-100} N=$3 HOME=$H timeout 270 /home/claude/werkzeug/Godot_v4.3-stable_linux.arm64 --headless --path . --fixed-fps 120 --script /home/claude/arbeit/mess/pro_viele.gd -- --nur GRABEN > /tmp/$2.log 2>&1
grep "^GRABEN" /tmp/$2.log | awk -v f=$2 '{n++; if($0~/NICHT/)x++; for(i=1;i<=NF;i++)if($i=="kipp"){s+=$(i+1);if($(i+1)>35)k++}} END{print f,"n",n,"nicht",x+0,"gekippt",k+0,"mittel",s/n}'
