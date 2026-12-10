#!/usr/bin/env python3
"""Fetch only the pinned public WebUI component and the project icon."""
from pathlib import Path
from urllib.request import urlopen
import io,zipfile
ROOT=Path(__file__).resolve().parents[1]
ASSET='https://github.com/LIghtJUNction/MagicNet/releases/download/v1.9.6/MagicNet-component-webui-cc9326fc3a81619d640f2ce6513f197e3ce9261da36f40d59a92469748519ae3.zip'
def main():
    assets=ROOT/'assets';assets.mkdir(exist_ok=True)
    if not (assets/'real-ui/webroot/index.html').exists():
        with urlopen(ASSET,timeout=60) as response: data=response.read()
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            destination=(assets/'real-ui').resolve()
            for item in archive.infolist():
                target=(destination/item.filename).resolve()
                if not target.is_relative_to(destination):raise ValueError('Unexpected archive path')
            archive.extractall(destination)
    icon=assets/'magicnet-icon.png'
    if not icon.exists():
        with urlopen('https://raw.githubusercontent.com/LIghtJUNction/MagicNet/0c9663ed/icon.png',timeout=60) as response:icon.write_bytes(response.read())
    print('Pinned WebUI and MagicNet icon ready.')
if __name__=='__main__':main()
