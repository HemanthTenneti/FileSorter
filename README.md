# File Sorter

A small Python tool that tidies up a messy folder by sorting every loose file into a folder for its type: images, documents, archives, installers and so on. It has a minimal dark desktop UI and a command-line mode.

**Project page:** [10eti.dev/projects/file-sorter](https://10eti.dev/projects/file-sorter) by Hemanth Tenneti

Getting more comfortable with Python, I wanted a project that would push my understanding of the language. A file sorter was a practical choice, since it made organising my desktop easier, and I went a step further by designing a very minimal user interface that does the job.

## Features

- **Sort a folder by file type** using the extension map in `fileExtensions.py`
- **Desktop UI** built with CustomTkinter: choose a folder, sort it, open it, and view file counts per folder and statistics per extension
- **Command-line mode:** pass a folder path and it sorts straight away, no window needed
- **Cleans up after itself:** empty folders are removed once the files have moved
- Only loose files are moved; existing folders are left alone

## How it works

1. `fileExtensions.py` holds a map from each file extension to a folder name.
2. The program scans the chosen folder for loose files and ignores sub-folders.
3. It creates the folders it needs from the map.
4. If it has permission to move items there, it moves each file into its folder.

## Usage

### Desktop app

```bash
python fileSort.py
```

Click **Choose directory**, then **Sort the files**.

### Command line

```bash
python "path/to/fileSort.py" "path/to/folder"
# e.g. python "C:/Users/test/FileSorter/fileSort.py" "C:/Users/test/Downloads"
```

### `FileSort` shortcut

With a little setup, you can type `FileSort` in any terminal to sort the folder you're in.

**PowerShell (Windows)**

1. Run `notepad $PROFILE`.
2. Add this function, replacing the path with where `fileSort.py` is saved:

   ```powershell
   function FileSort {
       $cwd = Get-Location
       python "Path/To/fileSort.py" $cwd
   }
   ```

3. Open a new terminal and run `FileSort` in any folder.

**bash / zsh**

1. Open `~/.bashrc` or `~/.zshrc`.
2. Add this function, replacing the path with where `fileSort.py` is saved:

   ```bash
   function FileSort() {
       python "Path/To/fileSort.py" .
   }
   ```

3. Open a new terminal and run `FileSort` in any folder.

## Requirements

- A compiled executable is available in the Releases section, so you can run that with no setup.
- To run from source you need Python 3 (the latest version is recommended) with Tkinter, plus CustomTkinter for the interface:

  ```bash
  pip install customtkinter
  ```

  Tkinter ships with most Python installers. On some Linux distributions you install it separately (for example `sudo apt install python3-tk`).

## Sorting map

- **Images:** `.jpg, .jpeg, .png, .gif, .bmp, .ico, .svp, .webp, .tif, .tiff, .eps, .ai, .psd, .jfif`
- **Executable Files:** `.exe, .msi, .bat, .cmd, .ps1, .vbs`
- **Dynamic Link Library Files:** `.dll`
- **System Files:** `.sys`
- **Fonts:** `.ttf, .otf, .eot, .woff, .woff2`
- **Archives:** `.zip, .tar, .7z, .cab, .gz, .tar, .zipx`
- **Documents:** `.pdf, .doc, .txt, .rtf, .xls, .xlsx, .ppt, .pptx, .csv, .pub`
- **Audio Files:** `.mp3, .wav, .ogg, .flac, .aac`
- **Video Files:** `.mp4, .avi, .wmv, .mov, .mpg, .mpeg, .webm`
- **Shortcut Files:** `.lnk`
- **Configuration Files:** `.ini, .cfg`
- **Log Files:** `.log`
- **Registry Entries:** `.reg`
- **Disk Images:** `.iso, .img`
- **Virtual Hard Disk Files:** `.vhd`
- **Data:** `.csv, .json, .xml`
- **Web Files:** `.html, .htm, .js, .php, .asp`
- **Scripts:** `.py, .bat, .ps1, .sh, .c, .cpp`
- **Database Files:** `.sql, .db, .mdb, .accdb`
- **Spreadsheets:** `.csv, .xml, .xlr`
- **Emails:** `.msg, .eml`
- **Contacts:** `.vcf`
- **Calendar:** `.ics`
- **Backup Files:** `.bak`
- **Temporary Files:** `.tmp`
- **Notebook Files:** `.ipynb`
- **Java Files:** `.java`
- **Java Class Files:** `.class`

## Customising

To change where a file type goes, edit the map in `fileExtensions.py` (and recompile if you use the executable).

## Future enhancements

- Let users choose their own folder for each file type during setup, instead of editing `fileExtensions.py`.
- Support more file types.
