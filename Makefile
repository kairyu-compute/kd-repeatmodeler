PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin
SHAREDIR ?= $(PREFIX)/share/mudirepeat
REPEATMASKER_INC ?=

.PHONY: all check test install uninstall

all: check

check:
	perl -c mudirepeat
	perl -c rmblast3-shims/makeblastdb
	perl -c rmblast3-shims/blastdbcmd
	perl -I. -c RepModelConfig.pm
	perl -I. -c BuildDatabase
	@if [ -n "$(REPEATMASKER_INC)" ]; then \
		perl -I. -I"$(REPEATMASKER_INC)" -c RepeatUtil.pm && \
		perl -I. -I"$(REPEATMASKER_INC)" -c RepeatModeler && \
		perl -I. -I"$(REPEATMASKER_INC)" -c Refiner && \
		perl -I. -I"$(REPEATMASKER_INC)" -c RepeatClassifier; \
	fi

test: check
	python3 tests/ci_mudirepeat_test.py

# Clean side-by-side install: installs MudiRepeat under $(SHAREDIR) and places
# only the `mudirepeat` entry point in $(BINDIR) without overwriting stock
# `RepeatModeler` or `BuildDatabase`.
install:
	install -d "$(DESTDIR)$(BINDIR)" "$(DESTDIR)$(SHAREDIR)"
	cp -R RepeatModeler BuildDatabase Refiner RepeatClassifier LTRPipeline TRFMask \
	      configure mudirepeat *.pm Matrices util rmblast3-shims LICENSE \
	      "$(DESTDIR)$(SHAREDIR)/"
	chmod 0755 "$(DESTDIR)$(SHAREDIR)/mudirepeat" \
	           "$(DESTDIR)$(SHAREDIR)/BuildDatabase" \
	           "$(DESTDIR)$(SHAREDIR)/RepeatModeler" \
	           "$(DESTDIR)$(SHAREDIR)/rmblast3-shims/makeblastdb" \
	           "$(DESTDIR)$(SHAREDIR)/rmblast3-shims/blastdbcmd"
	ln -sf "$(SHAREDIR)/mudirepeat" "$(DESTDIR)$(BINDIR)/mudirepeat"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/mudirepeat"
	rm -rf "$(DESTDIR)$(SHAREDIR)"
