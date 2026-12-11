.PHONY: env

# Create or update the project environment
env:
	@if conda env list | grep -q '^bpd-analysis[[:space:]]'; then \
		conda env update -n bpd-analysis -f environment.yml --prune; \
	else \
		conda env create -f environment.yml; \
	fi