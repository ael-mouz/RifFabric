Vagrant.configure("2") do |config|
  config.vm.box = "bento/ubuntu-24.04"
  config.vm.box_architecture = "amd64"
  config.vm.hostname = "badass-gns3"
  config.vm.boot_timeout = 600
  # Windows may reserve 2222; keep SSH on an explicit, overridable loopback port.
  config.vm.network "forwarded_port", guest: 22,
    host: Integer(ENV.fetch("BGP_SSH_PORT", "22222")), host_ip: "127.0.0.1",
    id: "ssh", auto_correct: false
  config.vm.synced_folder ".", "/vagrant", disabled: true
  # Windows reserves 2984-3083 on this host, so guest 3080 uses host 13080.
  config.vm.network "forwarded_port", guest: 3080,
    host: Integer(ENV.fetch("BGP_GNS3_PORT", "13080")), host_ip: "127.0.0.1", auto_correct: false
  [9443, 5000, 5002, 5004, 5006, 5008, 5010, 5012, 5014, 5016, 5018, 5020, 5022].each do |port|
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
     P2/_ael-mouz-1_g P2/_ael-mouz-2_g P2/README.md P3/README.md P3/_ael-mouz-1 P3/_ael-mouz-2 P3/_ael-mouz-3 P3/_ael-mouz-4
     P3/_ael-mouz-1_host P3/_ael-mouz-2_host P3/_ael-mouz-3_host].each_with_index do |file, i|
    config.vm.provision "source-#{i}", type: "file", run: "always",
      source: file, destination: "/home/vagrant/BGP/#{file}"
  end
end
