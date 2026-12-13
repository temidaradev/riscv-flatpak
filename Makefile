IMAGE = riscv-flatpak:local
KEYDIR = $(HOME)/.local/share/riscv-flatpak/gnupg/private-keys-v1.d
RUN = docker run --rm --tmpfs /tmp:exec,size=3g -v "$(CURDIR):/work:ro"

.PHONY: image build test sign
image:
	docker build -t $(IMAGE) .

build: image
	mkdir -p .cache .build
	$(RUN) -v "$(CURDIR)/.cache:/work/.cache" -v "$(CURDIR)/.build:/work/.build" $(IMAGE) scripts/build

test: build
	$(RUN) --network none $(IMAGE) scripts/export test

sign:
	test -d "$(KEYDIR)"
	$(RUN) --network none -v "$(KEYDIR):/root/.gnupg/private-keys-v1.d:ro" \
	    -v "$(CURDIR)/.site:/site" $(IMAGE) scripts/export release
