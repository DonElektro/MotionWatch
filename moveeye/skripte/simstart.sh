export HOME=/home/claude/simhome; cd /home/claude/simlauf
pgrep -x Xvfb >/dev/null || true
(Xvfb :88 -screen 0 1280x720x24 >/dev/null 2>&1 &) ; sleep 1
export DISPLAY=:88 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe
exec nohup /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --rendering-driver opengl3 --rendering-method gl_compatibility --audio-driver Dummy --resolution 1280x720 --path . -- --no-update --no-tour --stream --port 9461 > /home/claude/arbeit/simlauf.log 2>&1
