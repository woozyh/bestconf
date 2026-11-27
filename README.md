# bestconf

Downloading openvpn configs from protonvpn and test them for connection.

## Quick Start

```bash
# Clone the repository
git clone https://github.com/woozyh/bestconf.git
cd bestconf

# Install requierments on an env
pip install -r requierments.txt

# Setup help
python3 setup.py --help

# Example Setup
python3 setup.py -u username1 username2 -p password1 password2 -y configuration.yaml -r requierments.txt

# Run help
python run.py --help

# Run normally
python3 run.py -y configuration.yaml

# Run with proxy
python3 run.py -y configuration.yaml - p host:port

# Run connection test on configs
./testConfigs.sh -d /path/to/username/configs -y configuration.yaml -c

# Run speed test on configs
./testConfigs.sh -d /path/to/username/backup -y configuration.yaml -c -s
```
