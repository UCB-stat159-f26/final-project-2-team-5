.PHONY: env kernel all clean-data check-raw analysis test

#Create or update the project environment
env:
	@if conda env list | grep -q '^bpd-analysis[[:space:]]'; then \
		conda env update -n bpd-analysis -f environment.yml --prune; \
	else \
		conda env create -f environment.yml; \
	fi

#Register the project kernel
kernel:
	conda run -n bpd-analysis python -m ipykernel install --user --name bpd-analysis

#run all analyses and tests
all: check-raw
	$(MAKE) analysis
	$(MAKE) test

# Run data cleaning only when all raw datasets are available
check-raw:
	@if [ -f data/raw/calls_2016_2021.csv ] && \
	    [ -f data/raw/calls_current.csv ] && \
	    [ -f data/raw/collisions.csv ] && \
	    [ -f data/raw/stops_2020_2023.csv ] && \
	    [ -f data/raw/stops_2024_current.csv ]; then \
		echo "Raw datasets found. Running data cleaning."; \
		$(MAKE) clean-data; \
	else \
		echo "Raw datasets unavailable. Using existing processed datasets."; \
	fi

#Recreate cleaned datasets from raw data
clean-data: kernel
	conda run -n bpd-analysis jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bpd-analysis notebooks/01_data_cleaning.ipynb

#Execute analysis notebooks
analysis: kernel
	conda run -n bpd-analysis jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bpd-analysis notebooks/02_weekend_nights.ipynb
	conda run -n bpd-analysis jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bpd-analysis notebooks/03_darkness.ipynb
	conda run -n bpd-analysis jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bpd-analysis notebooks/04_calendar.ipynb

#Run tests
test:
	conda run -n bpd-analysis python -m pytest
