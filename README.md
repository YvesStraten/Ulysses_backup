# Ulysses backuper
This QtPy based application backups all sheets from Ulysses by using its x-callback-url backend. By default, it backs them up to `~/Downloads/Ulysses_backuped`. 

## Why
My dad wanted to switch to obsidian, but his Ulysses trial ran out, causing for him to not be able to back up all his sheets.

## Caveats
If Ulysses crashes (due to corrupted sheets), the exporting is aborted, and the remaining sheets are left out. This is not due to the program but due to Ulysses. The program I wrote will tell you how many sheets would have been left, but it is up to you to remove the erroneous sheets.

## Future plans
I will leave the project as is, feel free to open PRs, however, I will not be able to contribute much. I do not have a macbook. The machine I wrote this with was my father's.

## Installation
```bash
pip install -r requirements.txt
```

```bash
pyinstaller app.spec --noconfirm
```
This will output an app which you can then move to your `/Applications/` folder. *NOTE* You need to open this application at least once so that the `ulyssesbackuper://` deeplink is registered by MacOS.

### Development 
For development, I use this command to test out changes:
```bash
pyinstaller app.spec --noconfirm && ./dist/Ulysses\ Backuper.app/Contents/MacOS/ulyssesbackuper
```