[日本語](README.md) | English

# TrapNoteJ

TrapNoteJ is an app for organising camera-trap videos and still images and identifying the species in them, entirely on your own PC.

The AI (MegaDetector and SpeciesNet) suggests a species for each video, a person checks the suggestion, and the checked results can be used to retrain the AI for your own study site. Results are exported as CSV.

TrapNoteJ is the Japanese edition of [TrapNote](https://github.com/YoshihiroNakashima/trapnote). It has the same functions; the interface, the installer and the documents start in Japanese. Projects have the same format, so a project made with TrapNote opens as it is. If you prefer an application that starts in English, use TrapNote. The differences are listed in [docs/trapnotej.md](docs/trapnotej.md) (in Japanese).

![TrapNoteJ screen layout](docs/images/screen-layout.svg)

## Features

- **Built for video**: plays the MJPEG AVI files common in camera traps without waiting for conversion. Still images work too.
- **Runs on your own PC**: videos are never uploaded to the cloud, and the original files are left untouched.
- **No programming**: everything is done in a browser window. The interface is in Japanese and can be switched to English.
- **Adapts the AI to your study site**: retrain from your verified judgements and compare the accuracy before and after training.
- **Reuses your existing records**: import existing CSV files and Timelapse2 records.
- **Exports in standard formats**: besides CSV, export as Camtrap DP (the standard format for publishing and sharing camera-trap data) or in YOLO format (training data for object detection: images of video frames with their labels).
- **Measurements for density estimation**: draw the effective area in front of each camera and time how long animals stay inside it with the Enter key, as needed for the REST model. The times and the number of entries are written to the CSV.
- **Reproducible**: writes Python scripts that re-run the automated steps (detection, species classification and retraining) with the recorded settings, without the interface.

## Requirements

| Item | Details |
|---|---|
| OS | Windows (installer available). macOS on Apple silicon (a package with an install script). Linux: install from the source code. Intel Macs are not supported |
| Browser | Edge or Chrome |
| Disk | About 10 GB (Python environment and AI models) |
| Network | Only during installation and the first time the AI is used |
| GPU | Not required. An NVIDIA GPU (driver 570 or later) makes Auto ID and training faster |

## Installation

Most users install TrapNoteJ with the **installer** (Windows) or the **install package** (macOS). Both are downloaded from the [Releases page](https://github.com/YoshihiroNakashima/TrapNoteJ/releases/latest) and create the Python environment by themselves, so conda does not have to be installed beforehand.

If you have the source code instead (a clone of this repository, or a copy downloaded as a ZIP file), follow "From the source code" below. That is also the way to install on Linux. The program is the same in every case; only the way of installing it differs.

### Windows

1. Download `TrapNoteJ-Setup-….exe` from the [Releases page](https://github.com/YoshihiroNakashima/TrapNoteJ/releases/latest) and run it.
   If Windows shows "Windows protected your PC", click "More info" and then "Run anyway".
2. Check the install folder (default `C:\TrapNoteJ`) and click "Install". Installation takes 10–30 minutes.
3. Start TrapNoteJ from the "TrapNoteJ" icon on the desktop.

### macOS (Apple silicon)

1. Download `TrapNoteJ-…-macOS-apple-silicon.zip` from the [Releases page](https://github.com/YoshihiroNakashima/TrapNoteJ/releases/latest) and unzip it.
   Put the `TrapNoteJ` folder somewhere whose path has no spaces (for example, directly in your home folder).
2. Double-click `install-mac.command` in the folder. A Terminal window opens and creates the Python environment (about 10 minutes; an internet connection is needed).
   conda does not have to be installed: the script puts its own copy (Miniforge) inside the `TrapNoteJ` folder.
   If macOS refuses to open the file because it cannot verify the developer, allow it under System Settings → Privacy & Security ("Open Anyway"), or open Terminal, type `sh ` (with a space after it), drag `install-mac.command` into the window and press Return.
3. Start TrapNoteJ by double-clicking `TrapNoteJ.command` on the desktop.

### From the source code (Windows, macOS and Linux)

1. Install conda if you do not have it ([Miniforge](https://github.com/conda-forge/miniforge) is enough).
2. Get the source code. Either clone the repository:

   ```
   git clone https://github.com/YoshihiroNakashima/TrapNoteJ.git
   ```

   or download it as a ZIP file and unzip it.
3. Open a terminal in the folder that contains `app.py`. On Windows, open "Miniforge Prompt" (or "Anaconda Prompt") from the Start menu and type `cd /d ` followed by the path of that folder.
4. Run these four commands. The first three create the Python environment (5 to 20 minutes; an internet connection is needed), and the last one starts TrapNoteJ:

   ```
   conda env create -f env/trapnote-env.yml
   conda activate trapnote
   pip install --no-deps megadetector==10.0.28
   python app.py
   ```

TrapNoteJ opens in a browser window. Leave the terminal open while TrapNoteJ is running; it shows a log. From the second time on, open a terminal in the same folder and run `conda activate trapnote` and then `python app.py`.

- **Windows PC with an NVIDIA GPU**: the commands above install the CPU build of PyTorch. To use the GPU, quit TrapNoteJ if it is running, and run the following once after `conda activate trapnote` (the installer does this by itself):

  ```
  pip install --upgrade --force-reinstall --no-deps --index-url https://download.pytorch.org/whl/cu128 torch torchvision
  ```

- These steps do not use the `.bat` and `.command` files in the folder. The `.bat` files, which have Japanese names, are helper scripts for Japanese-language Windows. They are saved in the character encoding of Japanese Windows (Shift_JIS), so their messages can look garbled in a web browser.

If TrapNote is already installed on the PC, see "Switching from TrapNote" in section 2.5 of the user manual. Updating to a new version, uninstalling and fixing installation problems are covered in [chapter 2 of the user manual](docs/manual.md#2-installing-and-starting).

## Getting started

The first time, TrapNoteJ opens in Japanese. For English, click "EN" at the top right (the button then reads "日本語" and switches back). If a window is open on the screen, the first click only closes it, so click the button once more. The choice is kept for the next start.

1. Click "Open project" and choose your video folder (the parent folder that contains one folder per station).
2. In the "Choose the station folder" window, select the folders that correspond to your camera stations.
3. Click "Register species" and register the species that can occur at your study site (a project created with the English screen starts with an empty list; you can pick species from the list the AI knows for your country).
4. Click "Auto ID", then "Start". The AI suggests a species for each video, choosing among the species you registered.
5. Watch each video. If the suggestion is right, press Enter to confirm it. If it is wrong, choose the correct species first, then press Enter.
6. Save the results as CSV with "Export data".

Once you have verified enough videos, "Retrain" adapts the AI to your study site. See the **[user manual](docs/manual.md)** for the full procedure.

## Documentation

| Document | Contents |
|---|---|
| [User manual](docs/manual.md) ([Japanese](docs/manual.ja.md)) | How to use the app: installation, verification, retraining, export, keyboard shortcuts and troubleshooting |
| [Technical notes](docs/technical-notes.md) (in Japanese) | Thresholds of the judgement rules, procedures of the research edition, storage format, program structure and testing |
| [docs/trapnotej.md](docs/trapnotej.md) (in Japanese) | How TrapNoteJ relates to TrapNote, what differs, and how changes are carried over |
| [確認事項.md](確認事項.md) (in Japanese) | Change log (of TrapNote, up to entry 91) |

## Questions and bug reports

If something does not work, see [chapter 16 of the manual](docs/manual.md#16-troubleshooting) first. If that does not help, or if you have a request, please open an [issue](https://github.com/YoshihiroNakashima/TrapNoteJ/issues) (in Japanese or English).
For a bug, attaching `data\app.log` from the folder where the app is installed (`install.log` for installation problems) makes the cause easier to find. The log contains the paths of videos and folders; remove them first if you do not want them to be seen.

## Citation

A paper on TrapNote is in preparation. Until it is published, please cite the URL of this repository and the version you used (for example, v0.5.0). The material of the worked example in the paper (analysis code and so on) is in the [TrapNote repository](https://github.com/YoshihiroNakashima/trapnote/tree/main/worked_example).

## License

MIT License ([LICENSE](LICENSE)). The MegaDetector (MIT) and SpeciesNet (Apache 2.0) models are downloaded from their distributors the first time they are used and are not included in this repository.
