# Shared custom Docker images

These are the two image definitions created for P1 and reused unchanged in P2
and P3, as required by the subject. They are not separate versions per part.

The only image source files are P1/Dockerfile.host and P1/Dockerfile.router.
Both use Ubuntu 24.04, with different packages for host and router.
They have no COPY dependencies. Build inside the Linux VM:

```sh
cd /home/vagrant/BGP/P1
sudo docker build -f Dockerfile.host -t badass-host:1.1 .
sudo docker build -f Dockerfile.router -t badass-router:1.1 .
```

No Ethernet IP is configured in the images. Each part's device files define
its own interfaces, addresses, bridges and tunnels. The same image can create
many independent containers without sharing their runtime network state.

Each Dockerfile builds on its own, without COPY dependencies. The router enables
the packaged FRR daemons and starts FRR followed by an interactive Bash shell.
It keeps the package's default frr.conf. Set the GNS3 router start command to
empty (use the image CMD); hosts use /bin/sh.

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

After changing either Dockerfile, rebuild both images,
save badass-images.tar.gz, and re-export all three projects with that archive.
Existing containers keep their original image; create new test nodes to validate
the rebuilt image. No P2/P3 addresses, tunnels or peers belong in the image.
