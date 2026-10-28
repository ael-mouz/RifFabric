#!/usr/bin/env bash
set -Eeuo pipefail
export DEBIAN_FRONTEND=noninteractive
trap 'echo "ERROR: provisioning failed at line $LINENO" >&2' ERR

apt-get update
apt-get install -y --no-install-recommends software-properties-common ca-certificates curl gnupg \
  python3 git docker.io iproute2 iputils-ping iptables tcpdump bridge-utils \
  net-tools traceroute util-linux unzip vpcs busybox-static openssl libcap2-bin

# Ubuntu has an officially documented GNS3 PPA; no desktop GUI is installed.
add-apt-repository -y ppa:gns3/ppa
apt-get update
# GNS3's built-in Ethernet switch requires the Dynamips backend.
apt-get install -y --no-install-recommends gns3-server ubridge dynamips
command -v gns3server
command -v ubridge
command -v dynamips

systemctl enable --now docker
id -u gns3 >/dev/null 2>&1 || useradd --system --user-group --home-dir /opt/gns3 --create-home --shell /usr/sbin/nologin gns3
usermod -aG docker gns3
usermod -aG ubridge gns3
usermod -aG docker vagrant
# GNS3 runs without root; ubridge needs these capabilities to wire containers.
setcap cap_net_admin,cap_net_raw+ep /usr/bin/ubridge
mkdir -p /opt/gns3/{projects,images,appliances,.config/GNS3}
chown -R gns3:gns3 /opt/gns3

cat > /etc/systemd/system/gns3.service <<'UNIT'
[Unit]
Description=GNS3 headless server
Wants=network-online.target
After=network-online.target docker.service
Requires=docker.service

[Service]
Type=simple
User=gns3
Group=gns3
SupplementaryGroups=docker ubridge
Environment=HOME=/opt/gns3
WorkingDirectory=/opt/gns3
ExecStart=/usr/bin/gns3server --host 0.0.0.0 --port 3080
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now gns3
systemctl restart gns3

# Create an initial admin password once; keep it inside the VM, not the ZIP.
install -d -m 0700 /etc/badass
if [ ! -s /etc/badass/portainer-admin-password ]; then
  umask 077
  # 24 random hex characters (96 bits); local development lab only.
  openssl rand -hex 12 > /etc/badass/portainer-admin-password
fi
chmod 600 /etc/badass/portainer-admin-password

# Persist Portainer database. Recreate ONLY the container to add the
# admin-password-file flag, without losing the volume or initialized users.
docker volume inspect portainer_data >/dev/null 2>&1 || docker volume create portainer_data
docker image inspect portainer/portainer-ce:lts >/dev/null 2>&1 || docker pull portainer/portainer-ce:lts
if docker container inspect portainer >/dev/null 2>&1; then
  docker rm -f portainer >/dev/null
fi
docker run -d --name portainer --restart=always \
  -p 9443:9443 -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data:/data \
  -v /etc/badass/portainer-admin-password:/run/secrets/portainer_admin_password:ro \
  portainer/portainer-ce:lts \
  --admin-password-file /run/secrets/portainer_admin_password

for i in $(seq 1 45); do
  if curl -fsS http://127.0.0.1:3080/v2/version >/dev/null 2>&1; then break; fi
  sleep 2
done
systemctl is-active --quiet gns3 || { journalctl -u gns3 --no-pager -n 70; exit 1; }
curl -fsS http://127.0.0.1:3080/v2/version >/dev/null || { journalctl -u gns3 --no-pager -n 70; exit 1; }
docker ps --filter 'name=^/portainer$' --format '{{.Names}}' | grep -qx portainer
docker run --rm hello-world >/dev/null
curl --retry 15 --retry-delay 2 --retry-connrefused -kfsS https://127.0.0.1:9443/api/status >/dev/null
printf '\nREADY: GNS3 http://localhost:13080 | Portainer https://localhost:9443\n'

cat <<'HELP'

PORTAINER LOGIN: admin / password saved on the VM.
From Windows (project folder):
  vagrant ssh -c "sudo cat /etc/badass/portainer-admin-password"
GNS3: http://localhost:13080
Portainer: https://localhost:9443
The password is generated once and survives 'vagrant provision'.
HELP
