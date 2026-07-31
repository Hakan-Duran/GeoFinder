#!/bin/sh
# Generate network traffic between client and server on the data-plane interface.
# Executed inside the client node via: geofinder lab traffic basic-network

set -eu

IFACE="${GEOFINDER_TRAFFIC_IFACE:-eth1}"
DURATION="${GEOFINDER_TRAFFIC_DURATION:-0}"

discover_peer_ip() {
    iface="$1"

    my_ip=$(
        ip -4 -o addr show dev "$iface" |
        awk '{print $4}' |
        cut -d/ -f1
    )

    if [ -z "$my_ip" ]; then
        printf 'No IPv4 address found on %s\n' "$iface" >&2
        return 1
    fi

    printf 'Local %s address: %s\n' "$iface" "$my_ip" >&2

    prefix=$(printf '%s\n' "$my_ip" | cut -d. -f1-3)

    for last in $(seq 1 10); do
        candidate="${prefix}.${last}"

        [ "$candidate" = "$my_ip" ] && continue

        if ping -I "$iface" -c 1 -W 1 "$candidate" >/dev/null 2>&1; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done

    printf 'Could not discover peer IP on %s\n' "$iface" >&2
    return 1
}

send_traffic() {
    server_ip=$(discover_peer_ip "$IFACE")

    printf 'Peer IP on %s: %s\n' "$IFACE" "$server_ip"

    printf 'Sending ICMP echo requests via %s...\n' "$IFACE"
    ping -I "$IFACE" -c 5 "$server_ip"

    printf 'Sending HTTP requests via %s...\n' "$IFACE"

    if curl --interface "$IFACE" -sf "http://${server_ip}:8080/" -o /dev/null; then
        printf 'HTTP GET succeeded\n'
    fi

    if curl --interface "$IFACE" -sf "http://${server_ip}:8080/" -o /dev/null; then
        printf 'HTTP GET succeeded (2)\n'
    fi

    printf 'Traffic burst complete.\n'
}

if [ "$DURATION" -gt 0 ] 2>/dev/null; then
    end_time=$(( $(date +%s) + DURATION ))

    printf 'Generating traffic on %s for %ss...\n' "$IFACE" "$DURATION"

    while [ "$(date +%s)" -lt "$end_time" ]; do
        send_traffic
        sleep 2
    done
else
    send_traffic
fi

printf 'Traffic generation complete.\n'