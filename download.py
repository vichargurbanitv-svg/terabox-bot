# download.py
import requests
from tqdm import tqdm
from config import HEADERS

def download_file(url, filename=None):
    r = requests.get(url, headers=HEADERS, stream=True)
    if r.status_code != 200:
        print("Failed! Check cookie or link.")
        return
    
    if not filename:
        filename = url.split("/")[-1]
    
    total = int(r.headers.get('content-length', 0))
    with open(filename, 'wb') as f, tqdm(
        desc=filename,
        total=total,
        unit='B',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for chunk in r.iter_content(chunk_size=1024):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))
    
    print("Downloaded:", filename)

if __name__ == "__main__":
    link = input("Enter 1024terabox link: ").strip()
    download_file(link)
