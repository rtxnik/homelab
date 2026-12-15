SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
OUT := ../out/x10sdv
PRINT := base lid panel jaw gauge shield insert
DUMMIES := board cooler memory atx24 vga lan ipmi cage bezel HBA bracket fan support
PARTS := $(PRINT) $(DUMMIES) jaw-fit system installed
.PHONY: verify release geometry check package $(PRINT:%=slice-%) $(PARTS:%=verify-%) base lid panel coupons assembly

verify: geometry
	$(MAKE) check

geometry: assembly coupons
	agents-cad python template.py

base lid panel:
	agents-cad python case.py $@

coupons:
	agents-cad python coupons.py

assembly: base lid panel
	test -f ../out/t2.step || (cd .. && agents-cad python cad/model.py)
	agents-cad python assembly.py

check: $(PARTS:%=verify-%)
	test -x ../out/tests/bin/pytest || (uv venv --python 3.12 ../out/tests && uv pip install --python ../out/tests/bin/python pytest==9.2.0)
	./tests.sh

$(PARTS:%=verify-%): verify-%:
	agents-cad verify $(OUT)/$*.toml | tee $(OUT)/$*.log

$(PRINT:%=slice-%): slice-%:
	agents-cad render $(OUT)/$*.stl $(OUT)/$*.png --size 440 --views iso > $(OUT)/$*.render.json
	./slice.sh $*

release: verify
	$(MAKE) package

package: $(PRINT:%=slice-%)
	python3 tools/pack.py
