.PHONY: env kernel all clean-data analysis test

# Create or update the project environment
env:
	@if conda env list | grep -q '^bpd-analysis[[:space:]]'; then \
		conda env update -n bpd-analysis -f environment.yml --prune; \
	else \
		conda env create -f environment.yml; \
	fi

#Register the project kernel
kernel:
	conda run -n bpd-analysis python -m ipykernel install --user --name bpd-analysis

# un all analyses and tests
all: analysis test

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
