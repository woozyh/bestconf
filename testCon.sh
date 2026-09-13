#!/usr/bin/env bash

set -u
shopt -s nullglob

CONFIG_DIR="${1:?Usage: $0 config-directory credentials.txt}"
CREDENTIALS="${2:?Usage: $0 config-directory credentials.txt}"

CONNECT_WAIT=6
WAIT_AFTER_TEST=6

if [[ ! -d "$CONFIG_DIR" ]]; then
    echo "Configuration directory not found: $CONFIG_DIR" >&2
    exit 1
fi

if [[ ! -f "$CREDENTIALS" ]]; then
    echo "Credentials file not found: $CREDENTIALS" >&2
    exit 1
fi

username=$(
    sed -n 's/^[[:space:]]*username[[:space:]]*:[[:space:]]*//p' \
    "$CREDENTIALS" | head -n 1
)

password=$(
    sed -n 's/^[[:space:]]*password[[:space:]]*:[[:space:]]*//p' \
    "$CREDENTIALS" | head -n 1
)

if [[ -z "$username" || -z "$password" ]]; then
    echo "Credentials file must contain:" >&2
    echo "username: your_username" >&2
    echo "password: your_password" >&2
    exit 1
fi

auth_file=$(mktemp)
chmod 600 "$auth_file"
printf '%s\n%s\n' "$username" "$password" > "$auth_file"

cleanup_auth() {
    rm -f "$auth_file"
}

trap cleanup_auth EXIT

disconnect_session() {
    local session_path="$1"

    if [[ -n "$session_path" ]]; then
        echo "Disconnecting session: $session_path"

        openvpn3 session-manage \
            --path "$session_path" \
            --disconnect >/dev/null 2>&1 || true
    fi
}

configs=("$CONFIG_DIR"/*.ovpn)

if (( ${#configs[@]} == 0 )); then
    echo "No .ovpn files found in: $CONFIG_DIR"
    exit 0
fi

for config in "${configs[@]}"; do
    [[ -f "$config" ]] || continue

    config_dir=$(dirname "$config")
    config_name=$(basename "$config")

    temp_config=$(mktemp "$config_dir/.${config_name}.XXXXXX")
    log_file=$(mktemp)

    chmod 600 "$temp_config" "$log_file"

    # Preserve relative certificate/key paths.
    sed '/^[[:space:]]*auth-user-pass[[:space:]]/d' \
        "$config" > "$temp_config"

    printf '\nauth-user-pass %s\n' "$auth_file" >> "$temp_config"

    echo
    echo "Testing: $config"

    # Start OpenVPN 3 and capture its output.
    stdbuf -oL -eL openvpn3 session-start \
        --config "$temp_config" > "$log_file" 2>&1 &

    openvpn_pid=$!

    # Wait six seconds for "Connected to ...".
    sleep "$CONNECT_WAIT"

    # Display the output received so far.
    cat "$log_file"

    # Extract the session path.
    session_path=$(
        grep -oE '/net/openvpn/v3/sessions/[A-Za-z0-9_-]+' \
        "$log_file" | head -n 1
    )

    if grep -qE '^Connected to ' "$log_file"; then
        echo "SUCCESS: $config"

        disconnect_session "$session_path"

        # Stop the foreground session-start process.
        kill "$openvpn_pid" >/dev/null 2>&1 || true
        wait "$openvpn_pid" >/dev/null 2>&1 || true

        rm -f "$temp_config"
        echo "Keeping: $config"
    else
        echo "FAILED: $config"
        echo "Deleting: $config"

        disconnect_session "$session_path"

        kill "$openvpn_pid" >/dev/null 2>&1 || true
        wait "$openvpn_pid" >/dev/null 2>&1 || true

        rm -f "$temp_config"
        rm -f "$config"

        echo "Deleted: $config"
    fi

    rm -f "$log_file"

done

echo
echo "Finished testing all configurations."
