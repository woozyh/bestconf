#!/usr/bin/bash


set -u
shopt -s nullglob

YAML_FILE=""
CONFIG_DIR=""
CONNECT_WAIT=10
RUN_SPEED_TEST=0
RUN_CONNECTION_TEST=0

while getopts ":d:y:cs" opt; do
    case "$opt" in
        d) CONFIG_DIR="$OPTARG" ;;
        y) YAML_FILE="$OPTARG" ;;
        c) RUN_CONNECTION_TEST=1 ;;
        s) RUN_SPEED_TEST=1 ;;
        :) echo "Option -$OPTARG requires an argument." >&2; exit 1 ;;
        \?) echo "Unknown option -$OPTARG" >&2; exit 1 ;;
    esac
done
shift $((OPTIND - 1))

if [[ -z "$CONFIG_DIR" || -z "$YAML_FILE" ]]; then
    echo "Usage: $0 -d config-directory -y yaml-file -c [-s]" >&2
    exit 1
fi

if (( RUN_CONNECTION_TEST == 0 )); then
    echo "Nothing to do: pass -c to run the connection test." >&2
    exit 1
fi


if [[ ! -d "$CONFIG_DIR" ]]; then
    echo "Configuration directory not found: $CONFIG_DIR" >&2
    exit 1
fi

if [[ ! -f "$YAML_FILE" ]]; then
    echo "YAML file not found: $YAML_FILE" >&2
    exit 1
fi

email=""
IFS='/' read -r -a path_parts <<< "$CONFIG_DIR"
for part in "${path_parts[@]}"; do
    [[ -z "$part" ]] && continue
    if [[ "$part" == *@*.* ]]; then
        if grep -qF "  ${part}:" "$YAML_FILE"; then
            email="$part"
            break
        fi
    fi
done

if [[ -z "$email" ]]; then
    echo "Could not find an email in the config path that matches CREDENTIALS in: $YAML_FILE" >&2
    echo "Config path was: $CONFIG_DIR" >&2
    exit 1
fi

extract_item() {
    local want="$1"
    awk -v key="$email:" -v want="$want" '
        $0 ~ "^[[:space:]]{2}" key "[[:space:]]*$" { in_block=1; next }

        in_block {
            if ($0 ~ /^[^[:space:]]/) { exit }
            if ($0 ~ /^[[:space:]]{2}[^[:space:]-]/) { exit }
            if ($0 ~ /^[[:space:]]*-[[:space:]]/) {
                sub(/^[[:space:]]*-[[:space:]]*/, "")
                count++
                if (count == want) { print; exit }
            }
        }
    ' "$YAML_FILE"
}

username=$(extract_item 1)
password=$(extract_item 2)

if [[ -z "$username" || -z "$password" ]]; then
    echo "Could not extract username/password for $email from $YAML_FILE" >&2
    exit 1
fi

echo "Credentials loaded from: $YAML_FILE"
echo "  Email (path match): $email"
echo "  Username:           $username"
echo "  Password:           $password"
echo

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

PARENT_DIR=$(dirname "$CONFIG_DIR")
LINUX_DIR="$PARENT_DIR/linux"
ANDROID_DIR="$PARENT_DIR/android"
BACKUP_DIR="$PARENT_DIR/backup"

if [[ ! -d "$LINUX_DIR" ]]; then
    echo "Linux directory not found: $LINUX_DIR" >&2
    exit 1
fi

if [[ ! -d "$ANDROID_DIR" ]]; then
    echo "Android directory not found: $ANDROID_DIR" >&2
    exit 1
fi

if [[ ! -d "$BACKUP_DIR" ]]; then
    echo "Backup directory not found: $BACKUP_DIR" >&2
    exit 1
fi

for config in "${configs[@]}"; do
    [[ -f "$config" ]] || continue

    config_name=$(basename "$config")
    config_name_lower=$(printf '%s' "$config_name" | tr '[:upper:]' '[:lower:]')

    temp_config=$(mktemp "$CONFIG_DIR/.${config_name}.XXXXXX")
    log_file=$(mktemp)

    chmod 600 "$temp_config" "$log_file"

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
        echo "OpenVPN connected: $config"

        backup_config="$BACKUP_DIR/$config_name"
        cp -f "$config" "$backup_config"
        echo "Copied to backup: $backup_config"

        speed_ok=1

        if (( RUN_SPEED_TEST == 1 )); then
            curl_speed=$(
                curl -sS -o /dev/null \
                    --connect-timeout 10 \
                    --max-time 25 \
                    -w "%{speed_download}" \
                    "https://speed.cloudflare.com/__down?bytes=10000000" \
                    2>/dev/null
            )
            curl_exit=$?

            if [[ $curl_exit -ne 0 || -z "$curl_speed" ]]; then
                echo "FAILED (curl): $backup_config (curl exit=$curl_exit)"
                speed_ok=0
            else
                speed_kb=$(awk -v s="$curl_speed" 'BEGIN {printf "%.1f", s/1024}')
                echo "SUCCESS: $backup_config (speed: ${speed_kb} KB/s)"
            fi
        else
            echo "SUCCESS: $backup_config (connection only)"
        fi

        disconnect_session "$session_path"
        kill "$openvpn_pid" >/dev/null 2>&1 || true
        wait "$openvpn_pid" >/dev/null 2>&1 || true

        if (( RUN_SPEED_TEST == 1 )); then
            if (( speed_ok == 1 )); then
                linux_config="$LINUX_DIR/$config_name"
                cp -f "$backup_config" "$linux_config"

                android_config="$ANDROID_DIR/$config_name"

                if [[ "$config_name_lower" == *udp* ]]; then
                    sed '66d;67d;68d;' "$linux_config" > "$android_config"
                    chmod 600 "$linux_config" "$android_config"
                elif [[ "$config_name_lower" == *tcp* ]]; then
                    sed '64d;65d;66d;' "$linux_config" > "$android_config"
                    chmod 600 "$linux_config" "$android_config"
                else
                    echo "WARNING: cannot determine protocol (udp/tcp) from name: $config_name" >&2
                    echo "WARNING: no android config generated for: $config_name" >&2
                    chmod 600 "$linux_config"
                fi

                echo "Linux configuration:   $linux_config"
                [[ -f "$android_config" ]] && echo "Android configuration: $android_config"

                echo "Deleting from backup: $backup_config"
                rm -f "$backup_config"
                echo "Deleted from backup: $backup_config"
            else
                echo "Deleting from backup: $backup_config"
                rm -f "$backup_config"
                echo "Deleted from backup: $backup_config"
            fi
        fi

        rm -f "$temp_config"
    else
        echo "FAILED (no connection): $config"
        echo "Failed config kept in place: $config"

        disconnect_session "$session_path"

        kill "$openvpn_pid" >/dev/null 2>&1 || true
        wait "$openvpn_pid" >/dev/null 2>&1 || true

        rm -f "$temp_config"
    fi

    rm -f "$log_file"
done

echo
echo "Finished testing all configurations."
