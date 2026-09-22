# Makefile pour le projet PIEMER
SHELL := /bin/bash
install-chromium-deps:
	sudo apt-get update && apt-get install -y \
		libatk1.0-0 \
		libatk-bridge2.0-0 \
		libasound2 \
		libc6 \
		libcairo2 \
		libcups2 \
		libdbus-1-3 \
		libexpat1 \
		libfontconfig1 \
		libgbm1 \
		libgcc1 \
		libglib2.0-0 \
		libgtk-3-0 \
		libnspr4 \
		libnss3 \
		libpango-1.0-0 \
		libx11-6 \
		libx11-xcb1 \
		libxcb1 \
		libxcomposite1 \
		libxcursor1 \
		libxdamage1 \
		libxext6 \
		libxfixes3 \
		libxi6 \
		libxrandr2 \
		libxrender1 \
		libxss1 \
		libxtst6 \
		ca-certificates \
		fonts-liberation \
		libappindicator1 \
		libnss3 \
		xdg-utils \
	--no-install-recommends

setup:
	@echo "Setting up the environment..."
	@echo "Please run 'source env.sh' to set up the environment variables."
	
	sudo apt-get update && apt-get install -y \
		python3-venv \
		imagemagick \
		cmake \
		latexml \
		libtext-unidecode-perl \
		texlive-latex-recommended \
		texlive-fonts-extra \
		ghostscript \
		netpbm
	$(MAKE) install-chromium-deps
	python3 -m venv venv
	. venv/bin/activate && pip install scikit-build
	. venv/bin/activate && pip install -r requirements.txt

	sudo apt-get install -y chromium-browser || sudo apt-get install -y chromium

	chmod +x node_setup.sh && ./node_setup.sh

# Active l'environnement et lance le script principal
run:
	bash -c '. ./env.sh && . venv/bin/activate && python3 conversions/create_hf_dataset.py --image_folder source_data/PiEMER_sample --csv_path source_data/PiEMER_sample.csv --dpi 200 && python3 run_benchmark.py --models pix2tex --datasets PiEMER_sample'

# Nettoie l'environnement virtuel et node_modules
clean:
	rm -rf venv conversions/node_modules conversions/package-lock.json
