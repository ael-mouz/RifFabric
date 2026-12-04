# P1 - Docker images in GNS3

Build inside the VM:

```sh
cd /home/vagrant/BGP/P1
sudo docker build -f Dockerfile.host -t badass-host:1.1 .
sudo docker build -f Dockerfile.router -t badass-router:1.1 .
```

Create one host and one router in GNS3 using these images, Telnet consoles,
and an empty start command (use image CMD). Include ael-mouz in their names.
No cable or per-device IP address is required in P1.

The host contains BusyBox and network tools. The router contains FRR/Zebra,
BGP, OSPF and IS-IS; the Dockerfile enables the daemons and starts FRR.
Neither image presets interface IP addresses. Reuse both images in P2 and P3.

Check BusyBox on the host and the four processes on the router using the
matching equipment files. Use _ael-mouz-1_host on host_ael-mouz-1 and
_ael-mouz-2 on router_ael-mouz-1. Explain the services during correction.

P1.gns3project is a ZIP with the topology and shared Docker archive at
project-files/images/badass-images.tar.gz. GNS3 does not load that archive
automatically: extract it and run `gunzip -c badass-images.tar.gz | sudo docker load`
in the destination Linux compute before importing.
