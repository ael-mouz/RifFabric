# Shared custom Docker images

These are the two image definitions created for P1 and reused unchanged in P2
and P3, as required by the subject. They are not separate versions per part.

| Source | Tag | Role |
| --- | --- | --- |
| host/Dockerfile | badass-host:1.1 | Alpine with BusyBox and network tools |
| router/Dockerfile | badass-router:1.1 | Ubuntu with FRR zebra, bgpd, ospfd, isisd and BusyBox |

Build from this directory inside the Linux VM:

```sh
sudo docker build -t badass-host:1.1 host
sudo docker build -t badass-router:1.1 router
```

No Ethernet IP is configured in the images. Each part's device files define
its own interfaces, addresses, bridges and tunnels. The same image can create
many independent containers without sharing their runtime network state.

router/daemons enables the required services; router/frr.conf supplies their
base routing configuration. router/start.sh starts FRR and the interactive
shell used by the GNS3 console. These files are part of the image definition,
not convenience automation.

badass-images.tar.gz is the saved pair of built images, not another source
version. For a manual import, copy the archive into the compute VM and load:

```sh
gunzip -c badass-images.tar.gz | sudo docker load
```

The archive is also embedded in P1/P1.gns3project under
project-files/images/badass-images.tar.gz. Each completed portable part export
must include its required base images; a shared archive elsewhere in the
repository does not by itself make an export self-contained. GNS3 2.2 does not
automatically include/load Docker archives, so document the explicit load step.

After changing either Dockerfile or router startup/config files, rebuild the
images, save this archive, regenerate the optional automation payload, and
re-export affected portable projects after validating the running nodes.
