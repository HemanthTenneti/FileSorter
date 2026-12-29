# File Sorter in Blood

A port of `../fileSort.py` to [Blood](https://github.com/anomalyco/blood) 0.0.26.

| Path | Contents |
|---|---|
| `extensions.blood` | Extension to folder table |
| `sort.blood` | Sorting, file counts, extension counts |
| `main.blood` | Command line |
| `gui/` | The window, a separate package because it needs native code |
| `fonts/` | Instrument Serif, Geist and Geist Mono, with their SIL Open Font Licenses |
| `bench/compare.py` | Compares results and speed with the Python version |

## Build and run

Blood needs Clang 16+, and on Windows the Visual Studio C++ Build Tools with a Windows SDK.

```sh
blood test filesorter
blood build filesorter.main -o filesorter.exe
./filesorter.exe path/to/folder

blood build filesorter_gui.main -o filesorter-gui.exe
```

Keep `fonts/` next to `filesorter-gui.exe`. Without it, the window uses the system font.

The window has been built and run on Windows 11: choosing, sorting and opening a folder
and switching tabs work. That build used MinGW headers and import libraries with small
workarounds that are not in this repository; with the Windows SDK installed, none should be needed.

## Differences from the Python version

- With no folder given, the command line prints usage. The window is its own program.
- The window shows folder and extension counts as soon as a folder is chosen, not in message boxes.
  Each folder hangs from the top edge as a drip as long as its file count.
- On Windows a shader (`gui/shader.blood`) paints a moving background and scanlines. It speeds up after
  a sort, rests while another window is in use, and stays still if Windows animations are turned off.
  Without the shader the background is plain.
- There is no half-second pause before sorting.
- `Others` is created only when a file needs it. Python creates it, then deletes it if empty.
- An empty folder reached through a link or junction is left alone.
- When `A.TXT` replaces `a.txt` on Windows, the file ends up named `A.TXT`. Python keeps `a.txt`.
- `moveSpecificFileType` is not ported, because nothing calls it.

As in Python, a file **replaces** one of the same name already in the target folder, without asking,
and empty folders are deleted even if they were there before.

## Benchmarks

Median wall time per run, process start included. Ryzen 5 5625U, Windows 11, NTFS, Defender on,
Python 3.14.7, 1 KiB files. Blood and headless ran 10 times each, shipped 5.

| Files | Blood | Python, headless | Python, as shipped |
|---:|---:|---:|---:|
| 0 | 20 ms | 151 ms | 1363 ms |
| 100 | 118 ms | 284 ms | 1529 ms |
| 1000 | 812 ms | 1252 ms | 2516 ms |

*Headless* is the same sorting functions without the window or the 500 ms pause. *As shipped* runs
`fileSort.py FOLDER`, which loads CustomTkinter and creates the window even on the command line.

```sh
python bench/compare.py check filesorter.exe
python bench/compare.py bench filesorter.exe
```
