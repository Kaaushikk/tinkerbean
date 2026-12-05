"""Shared project-local Android tools and virtual-device configuration."""
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / '.local/android-tools'
AVD_NAME = 'Tinkerbean_API_36'
SERIAL = 'emulator-5580'
APP_ID = 'app.tinkerbean.companion'
IMAGE = 'system-images;android-36;google_apis;x86_64'
FLAGS = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0


def toolchain():
    file = TOOLS / 'toolchain.json'
    if not file.exists():
        raise SystemExit('Run python scripts/setup_android.py first.')
    config = json.loads(file.read_text('utf-8'))
    sdk = Path(config['sdkRoot'])
    env = os.environ.copy()
    env.update(JAVA_HOME=config['javaHome'], ANDROID_HOME=str(sdk), ANDROID_SDK_ROOT=str(sdk),
               GRADLE_USER_HOME=config['gradleHome'], ANDROID_USER_HOME=str(TOOLS / 'android-home'),
               ANDROID_EMULATOR_HOME=str(TOOLS / 'android-home'), ANDROID_AVD_HOME=str(TOOLS / 'avd'))
    env['PATH'] = str(Path(config['javaHome']) / 'bin') + os.pathsep + env['PATH']
    for directory in ('android-home', 'avd'):
        (TOOLS / directory).mkdir(parents=True, exist_ok=True)
    return sdk, env


def adb(*args, timeout=30, check=True):
    sdk, env = toolchain()
    return subprocess.run([str(sdk / 'platform-tools/adb.exe'), '-s', SERIAL, *args], env=env,
                          creationflags=FLAGS, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, check=check)
