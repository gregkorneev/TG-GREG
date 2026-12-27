PYTHON ?= python3

.PHONY: check publish

check:
	$(PYTHON) -B tools/check.py

publish: check
	@test "$$(git branch --show-current)" = main || { echo "Switch to main first"; exit 1; }
	@test -z "$$(git status --porcelain)" || { echo "Review the working tree before publishing"; exit 1; }
	git push --set-upstream origin main
	@test "$$(git rev-parse HEAD)" = "$$(git ls-remote --exit-code origin refs/heads/main | cut -f1)" || { echo "Remote main differs from HEAD"; exit 1; }
	@echo "Verified origin/main at $$(git rev-parse --short HEAD)"
