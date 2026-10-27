Vagrant.configure("2") do |config|
  config.vm.box = "bento/ubuntu-24.04"
  config.vm.box_architecture = "amd64"
  config.vm.hostname = "badass-gns3"
  config.vm.boot_timeout = 600
  config.vm.synced_folder ".", "/vagrant", disabled: true
  # Windows reserves 2984-3083 on this host, so guest 3080 uses host 13080.
  config.vm.network "forwarded_port", guest: 3080,
    host: Integer(ENV.fetch("BGP_GNS3_PORT", "13080")), host_ip: "127.0.0.1", auto_correct: false
  [9443, 5000, 5002, 5004, 5006].each do |port|
    config.vm.network "forwarded_port", guest: port, host: port,
      host_ip: "127.0.0.1", auto_correct: false
  end
  config.vm.provider "virtualbox" do |vb|
    vb.name = "BADASS-Ubuntu-GNS3"
    vb.gui = false
    vb.memory = Integer(ENV.fetch("BGP_RAM", "6144"))
    vb.cpus = Integer(ENV.fetch("BGP_CPUS", "4"))
  end
  config.vm.provision "environment", type: "shell", path: "automation/environment/provision.sh"
  config.vm.provision "manual-mode", type: "shell", run: "always",
    path: "automation/environment/manual-mode.sh"
  %w[host/Dockerfile router/Dockerfile router/start.sh router/daemons router/frr.conf
     network/ael-mouz-1_host.interfaces network/ael-mouz-2_router.interfaces README.md].each_with_index do |file, i|
    config.vm.provision "source-#{i}", type: "file", run: "always",
      source: "P1/#{file}", destination: "/home/vagrant/BGP/P1/#{file}"
  end
  # Explicit opt-in: vagrant provision --provision-with p1-payload,p1-restore
  config.vm.provision "p1-payload", type: "file", run: "never",
    source: "automation/p1/p1-payload.tar.gz", destination: "/tmp/p1-payload.tar.gz"
  config.vm.provision "p1-restore", type: "shell", run: "never",
    path: "automation/p1/install-p1.sh"
end
