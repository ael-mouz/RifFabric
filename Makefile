.DEFAULT_GOAL := help
VAGRANT ?= vagrant
PYTHON ?= python
MODE ?= multicast
PROJECT ?=
PROJECT_ARG = $(if $(PROJECT),--project "$(PROJECT)",)

.PHONY: help up ssh halt provision check status
help:
	@echo "make up / ssh / halt / provision / check / status"
	@echo "make setup-p1 / setup-p2 / setup-p3   Restore a completed part (optional)"
	@echo "make verify-p1 / verify-p2 / verify-p3 Check a running part"
	@echo "make export-p1 / export-p2 / export-p3 Save a portable part with images"
	@echo "Options: PYTHON=python PROJECT=name MODE=static or multicast (P2)"
	@echo "P3 commands report unfinished until P3 is implemented."
up:
	$(VAGRANT) up
ssh:
	$(VAGRANT) ssh
halt:
	$(VAGRANT) halt
provision:
	$(VAGRANT) provision
check:
	$(VAGRANT) validate
	$(VAGRANT) ssh -c "systemctl is-active gns3 docker"
status:
	$(VAGRANT) status
setup-%:
	$(PYTHON) automation/run.py setup $* $(PROJECT_ARG)
verify-%:
	$(PYTHON) automation/run.py verify $* $(PROJECT_ARG) --mode $(MODE)
export-%:
	$(PYTHON) automation/run.py export $* $(PROJECT_ARG)
