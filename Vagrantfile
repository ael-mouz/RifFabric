Vagrant.configure("2") do |config|
  config.vm.box = "bento/ubuntu-24.04"
  config.vm.box_architecture = "amd64"
  config.vm.hostname = "badass-gns3"
  config.vm.boot_timeout = 600
  config.vm.synced_folder ".", "/vagrant", disabled: true
  [3080, 9443, 5004, 5006].each do |port|
    config.vm.network "forwarded_port", guest: port, host: port,
      host_ip: "127.0.0.1", auto_correct: false
  end
  config.vm.provider "virtualbox" do |vb|
    vb.name = "BADASS-Ubuntu-GNS3"
    vb.gui = false
    vb.memory = Integer(ENV.fetch("BGP_RAM", "6144"))
    vb.cpus = Integer(ENV.fetch("BGP_CPUS", "4"))
  end
  config.vm.provision "shell", path: "scripts/provision.sh"
  config.vm.provision "file", source: "P1/p1-payload.tar.gz",
    destination: "/tmp/p1-payload.tar.gz", run: "always"
  config.vm.provision "shell", path: "P1/install-p1.sh", run: "always"
end
