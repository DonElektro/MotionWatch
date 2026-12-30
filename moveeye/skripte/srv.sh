#!/bin/bash
# srv.sh DATEI PORT  -> startet MoveEye Demo
cd /home/claude/arbeit; rm -rf cfg_$2; mkdir -p cfg_$2
cat > cfg_$2/motionwatch_settings.json <<J
{"cfg":{"source":"demo","extra_cams":[],"sim_on":false,"sim_url":"http://127.0.0.1:9","sim_auto":false,"sim_autostart":false,"sim_autostart_v2":false,"sim_autoupd":false,"update_url":"","lang":"de","desktop_notice":false,"setup_done":true,"https_extra":false,"ui_simple":false,"tours_auto":false,"patrol":false,"tausch_on":true}}
J
nohup python3 $1 --headless --demo --port $2 --bind 127.0.0.1 --config cfg_$2 --web-password "${PROBE_PW:?Probe-Passwort setzen}" > srv_$2.log 2>&1 &
echo $! > srv_$2.pid
