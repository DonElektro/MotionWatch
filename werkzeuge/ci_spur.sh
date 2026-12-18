#!/usr/bin/env bash
# Spuren im CI-Job (18.12.2026, Besitzer: «volles CI schneller, ohne weniger zu prüfen»): ein Job auf GitHub hat 4 Kerne, die
# Tests einer Gruppe liefen aber nacheinander. werkzeuge/ci_lauf.py --spuren N lässt N Tests gleichzeitig laufen, jeden in
# seiner Spur – damit sich gleichzeitige Tests nie in die Quere kommen, hat jede Spur:
#   - ein eigenes Netz (Netz-Namensraum «mw-spurK»: eigenes localhost, also eigene Ports; Internet über NAT wie bisher),
#   - ein eigenes /tmp (Xvfb-Sperren, feste Dateinamen in /tmp),
# und läuft als derselbe Benutzer mit derselben Umgebung wie bisher. Ohne sudo (lokal) gibt es keine Spuren: ci_lauf.py
# fällt dann laut auf «nacheinander» zurück.
#
#   sudo bash werkzeuge/ci_spur.sh einrichten N     # Netz-Namensräume mw-spur1 … mw-spurN anlegen (nur root)
#   sudo bash werkzeuge/ci_spur.sh weg N            # wieder entfernen
set -euo pipefail

aktion=${1:-}
n=${2:-0}
[ "$(id -u)" = 0 ] || { echo "ci_spur.sh: nur als root (sudo)" >&2; exit 1; }
[[ "$n" =~ ^[0-9]+$ ]] && [ "$n" -ge 1 ] && [ "$n" -le 8 ] || { echo "ci_spur.sh: Anzahl 1-8" >&2; exit 1; }

case "$aktion" in
  einrichten)
    raus=$(ip route show default | awk '{print $5; exit}')
    [ -n "$raus" ] || { echo "ci_spur.sh: keine Standard-Route" >&2; exit 1; }
    sysctl -qw net.ipv4.ip_forward=1
    # DNS: der Runner fragt 127.0.0.53 (systemd-resolved) - das gibt es im eigenen Netz nicht, also die echten Server
    dns=/run/systemd/resolve/resolv.conf
    [ -s "$dns" ] || dns=/etc/resolv.conf
    for k in $(seq 1 "$n"); do
      ns=mw-spur$k
      ip netns del "$ns" 2> /dev/null || true
      ip link del "mwv$k" 2> /dev/null || true
      ip netns add "$ns"
      mkdir -p "/etc/netns/$ns"
      grep -v '^nameserver 127\.' "$dns" > "/etc/netns/$ns/resolv.conf" || true
      grep -q '^nameserver' "/etc/netns/$ns/resolv.conf" || echo "nameserver 168.63.129.16" >> "/etc/netns/$ns/resolv.conf"
      ip link add "mwv$k" type veth peer name "mwp$k"
      ip link set "mwp$k" netns "$ns"
      ip addr add "10.77.$k.1/24" dev "mwv$k"
      ip link set "mwv$k" up
      ip netns exec "$ns" ip link set lo up
      ip netns exec "$ns" ip addr add "10.77.$k.2/24" dev "mwp$k"
      ip netns exec "$ns" ip link set "mwp$k" up
      ip netns exec "$ns" ip route add default via "10.77.$k.1"
      iptables -t nat -C POSTROUTING -s "10.77.$k.0/24" -o "$raus" -j MASQUERADE 2> /dev/null \
        || iptables -t nat -A POSTROUTING -s "10.77.$k.0/24" -o "$raus" -j MASQUERADE
      # Docker auf dem Runner setzt FORWARD auf DROP - die Spur ausdrücklich erlauben
      iptables -C FORWARD -i "mwv$k" -j ACCEPT 2> /dev/null || iptables -I FORWARD -i "mwv$k" -j ACCEPT
      iptables -C FORWARD -o "mwv$k" -j ACCEPT 2> /dev/null || iptables -I FORWARD -o "mwv$k" -j ACCEPT
    done
    echo "Spuren eingerichtet: $n (eigenes Netz je Spur, Ausgang über $raus)"
    ;;
  weg)
    for k in $(seq 1 "$n"); do
      ip netns pids "mw-spur$k" 2> /dev/null | xargs -r kill -9 2> /dev/null || true
      ip netns del "mw-spur$k" 2> /dev/null || true
      ip link del "mwv$k" 2> /dev/null || true
      rm -rf "/etc/netns/mw-spur$k"
    done
    ;;
  *)
    echo "ci_spur.sh einrichten|weg N" >&2; exit 1 ;;
esac
