#!/usr/bin/env bash

set -u
shopt -s nullglob

CONFIG_DIR="${1:?Usage: $0 config-directory credentials.txt}"
CREDENTIALS="${2:?Usage: $0 config-directory credentials.txt}"

CONNECT_WAIT=6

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

# Create destination directories if they do not already exist.
LINUX_DIR="$CONFIG_DIR/linux"
ANDROID_DIR="$CONFIG_DIR/android"

mkdir -p "$LINUX_DIR" "$ANDROID_DIR"

for config in "${configs[@]}"; do
    [[ -f "$config" ]] || continue

    config_name=$(basename "$config")

    temp_config=$(mktemp "$CONFIG_DIR/.${config_name}.XXXXXX")
    log_file=$(mktemp)

    chmod 600 "$temp_config" "$log_file"

    # Preserve relative certificate/key paths.
    sed '/^[[:space:]]*auth-user-pass[[:space:]]/d' \
        "$config" > "$temp_config"

    printf '\nauth-user-pass %s\n' "$auth_file" >> "$temp_config"

    echo
    echo "Testing: $config"

    stdbuf -oL -eL openvpn3 session-start \
        --config "$temp_config" > "$log_file" 2>&1 &

    openvpn_pid=$!

    sleep "$CONNECT_WAIT"

    cat "$log_file"

    session_path=$(
        grep -oE '/net/openvpn/v3/sessions/[A-Za-z0-9_-]+' \
            "$log_file" | head -n 1
    )

    if grep -qE '^Connected to ' "$log_file"; then
        echo "SUCCESS: $config"

        disconnect_session "$session_path"

        kill "$openvpn_pid" >/dev/null 2>&1 || true
        wait "$openvpn_pid" >/dev/null 2>&1 || true

        # Keep the original connected configuration in the linux directory.
        linux_config="$LINUX_DIR/$config_name"
        mv -f "$config" "$linux_config"

        # Create the Android version with lines 66, 67, and 68 removed.
        android_config="$ANDROID_DIR/$config_name"
        sed '66d;67d;68d;' "$linux_config" > "$android_config"

        chmod 600 "$linux_config" "$android_config"

        rm -f "$temp_config"

        echo "Linux configuration:   $linux_config"
        echo "Android configuration: $android_config"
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
