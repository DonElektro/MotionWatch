#!/bin/bash
grep -v "^ERROR\|^   at\|Godot\|cleanup\|leaked\|^$" /tmp/h2_$1.txt | cut -c1-${2:-240}
