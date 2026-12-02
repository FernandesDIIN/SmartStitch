# SmartStitch

SmartStitch combines webtoon, manhwa and manhua images and splits them into pages for editing. This fork of [MechTechnology/SmartStitch](https://github.com/MechTechnology/SmartStitch) adds a refreshed interface and a conservative detector that looks for full-width white or black bands before cutting.

## Features

- Interface in English, Portuguese and Spanish, with system, light and dark themes.
- Safe-band detection to reduce cuts through lettering, balloons and artwork.
- WebP pages are kept below 16,000 pixels high. If no safe band exists within that limit, SmartStitch makes a cut and warns you to review it.
- PNG, WebP, JPEG, PSD and other output formats; profiles and a folder queue.
- Select several chapter folders at once or add them individually. Each folder is processed separately, in sequence.

A uniform band cannot guarantee that every balloon or drawing remains intact. Review the generated pages, especially when a forced-cut warning appears. WebP also has a maximum **width** of 16,383 pixels; choose a smaller width or a different format if needed.

## Folder queue

Open **Folder queue** and add folders individually, or select multiple immediate subfolders of a parent folder. Start processing to handle the queue in order, using the same settings for each folder. Results are saved beside each input as `folder [stitched]`. A non-empty queue takes priority over the main input field; clear it to return to single-folder processing. To protect existing output, a queued folder is skipped if its output folder is not empty. At the end, a summary lists successes, failures and any forced WebP cuts.

## Download for Windows

When a Windows build has been published, find it under this repository's **Releases**. For the portable ZIP, extract the entire folder and run `SmartStitch.exe`; the files beside the executable are required.

## Build from source on Windows

Install Python 3.10 with the Python launcher, then run `compilar-windows.bat`. The application is created in `dist/SmartStitch/`. Optionally open `INNO-SETUP.iss` in Inno Setup 6 to create an installer after the application has been built. The GitHub Actions workflow also builds a portable Windows ZIP as a workflow artifact.

## Credits and license

Based on [SmartStitch](https://github.com/MechTechnology/SmartStitch), created by MechTechnology. Distributed under the original [MIT license](LICENSE).

## Image input and faster WebP

The folder picker uses the native system dialog and remembers the last location across the main input and queue. The queue supports filtering subfolders by name, checking the visible results and reordering chapters by dragging. Previous stitched/processed output folders are excluded from recursive input discovery, as is a custom output folder inside the input tree.

Input formats now include AVIF, GIF, APNG, TIF/TIFF, JPEG 2000, QOI, DDS, ICO, PCX, PNM, SGI and the existing PNG/JPEG/WebP/BMP/TGA/PSD/PSB formats. Animated and multipage images use the first frame only. AVIF requires Pillow 11.3+ with its native decoder (included in standard Windows x64 wheels). HEIC and SVG are not supported by this change.

WebP encoding uses up to six workers with an estimated encoder-memory bound and a faster compression method (2). The selected quality, resolution, cut positions and numbering remain unchanged; encoded sizes and exact pixels can differ because of the encoder effort setting. Other output formats remain sequential. Build from source again to update a previously packaged executable.
