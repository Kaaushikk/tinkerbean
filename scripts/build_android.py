"""Build a sideloadable development APK with the project-local Android tools."""
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent


def main():
    config_file = ROOT / '.local/android-tools/toolchain.json'
    if not config_file.exists():
        raise SystemExit('Run python scripts/setup_android.py first (Windows, JDK 21 / SDK 36).')
    config = json.loads(config_file.read_text('utf-8'))
    env = os.environ.copy()
    env.update(JAVA_HOME=config['javaHome'], ANDROID_HOME=config['sdkRoot'],
               ANDROID_SDK_ROOT=config['sdkRoot'], GRADLE_USER_HOME=config['gradleHome'])
    env['PATH'] = str(Path(config['javaHome']) / 'bin') + os.pathsep + env['PATH']
    subprocess.run([str(ROOT / 'android/gradlew.bat'), '--no-daemon', '--console=plain', ':app:assembleDebug'],
                   cwd=ROOT / 'android', env=env, check=True)
    apk = ROOT / 'android/app/build/outputs/apk/debug/app-debug.apk'
    tools = Path(config['sdkRoot']) / 'build-tools/36.0.0'
    subprocess.run([str(tools / 'apksigner.bat'), 'verify', '--verbose', str(apk)], env=env, check=True)
    metadata = subprocess.run([str(tools / 'aapt2.exe'), 'dump', 'badging', str(apk)], env=env,
                              check=True, capture_output=True, text=True).stdout
    for line in metadata.splitlines():
        if line.startswith(('package:', 'minSdkVersion:', 'sdkVersion:', 'targetSdkVersion:', 'application:', 'launchable-activity:')):
            print(line, flush=True)
    output = ROOT / 'downloads/Tinkerbean-Pocket-0.1.0-debug.apk'
    output.parent.mkdir(exist_ok=True)
    shutil.copy2(apk, output)
    print('Installable development APK: ' + str(output), flush=True)


if __name__ == '__main__':
    main()
