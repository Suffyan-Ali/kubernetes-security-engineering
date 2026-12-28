PYTHON ?= python3

.PHONY: verify test manifests docs guide integration
verify: manifests test docs
	$(PYTHON) tools/check-shell.py
	$(PYTHON) supplemental/hindi-course/bin/offline-check
	$(PYTHON) supplemental/hindi-course/bin/audit-review

manifests:
	$(PYTHON) scripts/check-manifests.py

test:
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) modules/27-app-security-debug/test_object_authorization.py
	$(PYTHON) -m unittest discover -s supplemental/foundations/tests -v

docs:
	$(PYTHON) tools/validate-repository.py

guide:
	$(PYTHON) tools/build-guide.py

integration:
	bash tools/integration-test.sh
