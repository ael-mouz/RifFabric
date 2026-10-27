# P1 - correction files and manual setup

The essential material is host/Dockerfile, router/Dockerfile, router/daemons,
router/frr.conf, router/start.sh, per-device network/ configurations, the saved
custom images in images/, and the portable P1.gns3project export. Explain how
these files create functioning hosts and a router with the required protocols.
The optional VM/topology automation is under ../automation/.

## 1. Build your images yourself

Run vagrant up then vagrant ssh from the repository root. Inside Ubuntu, make
a working copy that will not be refreshed on the next startup:

```sh
cp -a /home/vagrant/BGP/P1 /home/vagrant/P1-practice
cd /home/vagrant/P1-practice
sudo docker build -t p1-host:manual host
sudo docker build -t p1-router:manual router
sudo docker images
```

Read both Dockerfiles before building. The host uses Alpine with BusyBox and
network tools. The router uses Ubuntu with FRRouting and BusyBox. Its start.sh
starts FRR according to daemons, loads frr.conf, and opens an interactive shell.
No Ethernet IP address is baked into either image.

## 2. Create the GNS3 topology yourself

Open http://localhost:13080 and create a project named P1-practice. Create Docker
templates using p1-host:manual and p1-router:manual. Give the host one adapter,
the router two adapters, and select telnet consoles. The host start command is
/bin/sh; the router command is /start.sh (also their image defaults).

Add nodes named ael-mouz-1_host and ael-mouz-2_router. Connect host eth0 to
router eth0, start both nodes, and open their consoles. Router eth1 is unused.
GNS3 WebClient handles browser console links. Default VM forwarding includes
5000, 5002, 5004 and 5006; if GNS3 chooses another console port, add its mapping
to the Vagrantfile and apply it with vagrant reload.

## 3. Configure the interfaces yourself

The network/ files show the saved configuration; they are not automatically
applied in manual mode. In the host console:

```sh
ip link set eth0 up
ip addr add 192.0.2.1/30 dev eth0
```

In the router console:

```sh
ip link set eth0 up
ip addr add 192.0.2.2/30 dev eth0
```

These commands configure the current runtime. To persist the addresses, save
the matching network/ contents in the node's GNS3 network configuration and
restart/check the node. Keep IP configuration outside the reusable images.

## 4. Verify and export

Host console:

```sh
busybox echo OK
ip -br address
ping -c 3 192.0.2.2
```

Router console:

```sh
busybox echo OK
ip -br address
pgrep -x zebra
pgrep -x bgpd
pgrep -x ospfd
pgrep -x isisd
vtysh -c "show running-config"
ping -c 3 192.0.2.1
```

Expect both pings to succeed and each pgrep command to print a process ID.
The configuration defines BGP AS 65000/router ID 1.1.1.1, OSPF and IS-IS LAB.
With one router, routing-protocol neighbors are not expected.

Export the finished project as a ZIP-compressed portable P1.gns3project and
include the base images. GNS3 2.2 omits Docker image archives even when image
inclusion is selected. Save the image tags you actually used with docker save
and include that archive with your export; document the docker load step.
The existing export is the saved reference lab. Export your own practice project
after completing and verifying it.

For reference, the saved images can be loaded manually (copy the archive into
the compute VM first; default startup copies only the small source files):

    gunzip -c images/p1-docker-images.tar.gz | sudo docker load

The same saved archive is bundled under project-files/images/ inside the
existing portable project. It contains badass-host:1.1 and badass-router:1.1,
which differ in tag from the manual practice images built above.
