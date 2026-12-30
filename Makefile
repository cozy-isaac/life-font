PY ?= python3

all: font
font:                 ## build the font and copy it into the site
	cd font && $(PY) build.py Life && cp Life.woff2 ../docs/
	$(PY) tools/stamp.py
test: font            ## random words against a separate Python version
	cd font && $(PY) check.py Life.ttf 5000
serve:
	$(PY) -m http.server -d docs 8000
.PHONY: all font test serve
