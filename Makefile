# Builds the five small Windows files from src/. Needs only the MinGW compiler.
CC      = x86_64-w64-mingw32-gcc
CFLAGS  = -O2 -Wall -Wextra -Werror -s -Wl,--no-insert-timestamp

all: build/MFSENSORGROUP.dll build/apiinfo.dll build/gamesignal.exe build/keybridge.exe build/tray.exe

build/MFSENSORGROUP.dll: src/mfsensorgroup.c src/keynames.c | build
	$(CC) $(CFLAGS) -shared -o $@ $^
build/apiinfo.dll: src/apiinfo.c | build
	$(CC) $(CFLAGS) -shared -o $@ $^
build/gamesignal.exe: src/gamesignal.c | build
	$(CC) $(CFLAGS) -mwindows -o $@ $^
build/keybridge.exe: src/keybridge.c | build
	$(CC) $(CFLAGS) -mwindows -o $@ $^ -lws2_32
build/tray.exe: src/tray.c | build
	$(CC) $(CFLAGS) -mwindows -o $@ $^
build:
	mkdir -p build

test: all
	python3 -m unittest discover -s tests -v
	bash -n ghub

clean:
	rm -rf build
.PHONY: all test clean
