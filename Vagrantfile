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
  %w[images/host/Dockerfile images/router/Dockerfile images/router/start.sh
     images/router/daemons images/router/frr.conf images/README.md
     P1/_ael-mouz-1_host P1/_ael-mouz-2 P1/README.md
     P2/_ael-mouz-1_host P2/_ael-mouz-2_host P2/_ael-mouz-1_s P2/_ael-mouz-2_s
     P2/_ael-mouz-1_g P2/_ael-mouz-2_g P2/README.md P3/README.md].each_with_index do |file, i|
    config.vm.provision "source-#{i}", type: "file", run: "always",
      source: file, destination: "/home/vagrant/BGP/#{file}"
  end
end
