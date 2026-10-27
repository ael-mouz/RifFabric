.DEFAULT_GOAL := help
VAGRANT ?= vagrant
PYTHON ?= python

.PHONY: help up ssh halt provision auto-p1 package check status
help:
	@echo "make up        Start the environment and copy basic P1 files (manual practice)"
	@echo "make ssh       Open Ubuntu; sources are in /home/vagrant/BGP/P1"
	@echo "make halt      Shut down the VM"
	@echo "make provision Reinstall environment tools and refresh basic files"
	@echo "make auto-p1   Explicitly restore the saved, fully configured P1"
	@echo "make package   Repackage sources for the optional automated restore"
	@echo "make check     Validate Vagrant and query the VM services"
	@echo "make status    Show VM status"
up:
	$(VAGRANT) up
ssh:
	$(VAGRANT) ssh
halt:
	$(VAGRANT) halt
provision:
	$(VAGRANT) provision
auto-p1: up
	$(VAGRANT) provision --provision-with p1-payload,p1-restore
package:
	$(PYTHON) automation/p1/package.py
check:
	$(VAGRANT) validate
	$(VAGRANT) ssh -c "systemctl is-active gns3 docker"
status:
	$(VAGRANT) status
