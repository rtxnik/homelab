SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
OUT := ../out/x10sdv
CASE := base deck bridge lid panel rear
COUPONS := first-layer strap insert jaw gauge shield
PRINT := $(CASE) $(COUPONS)
DUMMIES := board cooler memory atx24 vga lan ipmi cage shim bezel cables HBA bracket fan support
PARTS := $(PRINT) $(DUMMIES) jaw-fit bridge-fit system installed
.PHONY: verify release geometry check package creality creality-all $(PRINT:%=slice-%) $(PARTS:%=verify-%) $(CASE) coupons assembly

verify: geometry
	$(MAKE) check

geometry: assembly coupons
	agents-cad python template.py
	agents-cad python tools/illustrate.py

$(CASE):
	agents-cad python case.py $@

coupons: bridge
	agents-cad python coupons.py

assembly: $(CASE)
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

creality:
	python3 tools/creality.py

creality-all: release
	python3 tools/creality.py --all

release: verify
	$(MAKE) package

package: $(PRINT:%=slice-%)
	agents-cad python tools/models.py $(PRINT)
	python3 tools/pack.py --case $(CASE) --coupons $(COUPONS) --specs $(PARTS)
