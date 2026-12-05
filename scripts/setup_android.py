"""Prepare a project-local Java/Android toolchain, without changing system settings."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / ".local" / "android-tools"
SDK = TOOLS / "sdk"
DOWNLOADS = TOOLS / "downloads"


def fetch_json(url):
    with urlopen(Request(url, headers={"User-Agent": "Tinkerbean-Build/0.1"}), timeout=60) as response:
        return json.load(response)


def download(url, path, expected, algorithm="sha256"):
    if path.exists() and hashlib.new(algorithm, path.read_bytes()).hexdigest() == expected:
        return
    print("Downloading " + path.name + "...", flush=True)
    digest = hashlib.new(algorithm)
    with urlopen(Request(url, headers={"User-Agent": "Tinkerbean-Build/0.1"}), timeout=90) as response, path.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise RuntimeError("Downloaded tool did not match its published checksum: " + path.name)


def extract(archive, target):
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as bundle:
        for entry in bundle.infolist():
            if not (target / entry.filename).resolve().is_relative_to(target.resolve()):
                raise RuntimeError("Archive contains an unexpected path.")
        bundle.extractall(target)


def main():
    if sys.platform != "win32":
        raise RuntimeError("This bootstrap is for Windows. Other systems can use an existing JDK 21 and Android SDK.")
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    java = next(TOOLS.glob("jdk-*/bin/java.exe"), None)
    if not java:
        assets = fetch_json("https://api.adoptium.net/v3/assets/latest/21/hotspot?architecture=x64&image_type=jdk&os=windows")
        package = assets[0]["binary"]["package"]
        archive = DOWNLOADS / package["name"]
        download(package["link"], archive, package["checksum"])
        extract(archive, TOOLS)
        java = next(TOOLS.glob("jdk-*/bin/java.exe"))
    # Pin the mature sdkmanager toolchain rather than the new agent-oriented CLI.
    manager = SDK / "cmdline-tools" / "19.0" / "bin" / "sdkmanager.bat"
    if not manager.exists():
        url = "https://dl.google.com/android/repository/repository2-3.xml"
        with urlopen(url, timeout=60) as response:
            metadata = ET.fromstring(response.read())
        packages = [p for p in metadata.iter() if p.tag.split('}')[-1] == 'remotePackage' and p.attrib.get('path') == 'cmdline-tools;19.0']
        if not packages:
            raise RuntimeError("Google's repository did not list the current command-line tools.")
        archive_entry = next(a for a in packages[0].findall('.//archive') if a.findtext('host-os') == 'windows')
        complete = archive_entry.find('complete')
        checksum = complete.find('checksum')
        algorithm = checksum.attrib.get('type', 'sha1')
        archive = DOWNLOADS / complete.findtext('url')
        download("https://dl.google.com/android/repository/" + archive.name, archive, checksum.text.strip(), algorithm)
        extract(archive, DOWNLOADS / "sdk-19-extracted")
        manager.parent.parent.parent.mkdir(parents=True, exist_ok=True)
        (DOWNLOADS / "sdk-19-extracted" / "cmdline-tools").rename(manager.parent.parent)
    env = os.environ.copy()
    env.update(JAVA_HOME=str(java.parent.parent), ANDROID_HOME=str(SDK), ANDROID_SDK_ROOT=str(SDK),
               GRADLE_USER_HOME=str(TOOLS / "gradle-cache"))
    env['PATH'] = str(java.parent) + os.pathsep + env['PATH']
    print("Preparing Android SDK licenses and build packages...", flush=True)
    # Standard SDK license acceptance needed for the user-authorized local Android build.
    subprocess.run([str(manager), "--sdk_root=" + str(SDK), "--licenses"], input="y\n" * 50, text=True,
                   env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run([str(manager), "--sdk_root=" + str(SDK), "platform-tools", "platforms;android-36", "build-tools;36.0.0"],
                   input="y\n" * 30, text=True, env=env, check=True)
    if not (SDK / 'platforms' / 'android-36' / 'android.jar').exists() or not (SDK / 'build-tools' / '36.0.0' / 'aapt2.exe').exists():
        raise RuntimeError('Android platform/build tools were not installed correctly.')
    config = {"javaHome": env["JAVA_HOME"], "sdkRoot": str(SDK), "gradleHome": env["GRADLE_USER_HOME"]}
    (TOOLS / "toolchain.json").write_text(json.dumps(config, indent=2), "utf-8")
    (ROOT / "android" / "local.properties").write_text("sdk.dir=" + str(SDK).replace("\\", "/").replace(":", "\\:") + "\n", "utf-8")
    print("Project-local Android toolchain ready.", flush=True)


if __name__ == '__main__':
    main()
