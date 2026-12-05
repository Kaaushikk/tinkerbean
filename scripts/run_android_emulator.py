"""Boot the project's virtual phone and update its app without erasing progress."""
import argparse
import subprocess
import time
from android_device import APP_ID, AVD_NAME, ROOT, SERIAL, TOOLS, FLAGS, adb, toolchain
from android_window import show_phone_window


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--headless', action='store_true', help='Run without a phone window for automated tests.')
    parser.add_argument('--build', action='store_true', help='Rebuild the APK before installing it.')
    parser.add_argument('--stop', action='store_true', help='Close only this project’s virtual phone, keeping its data.')
    args = parser.parse_args()
    sdk, env = toolchain()
    if args.stop:
        name = adb('emu', 'avd', 'name', timeout=10, check=False)
        if name.returncode:
            print('The Tinkerbean test phone is already stopped.', flush=True)
            return
        if name.stdout.splitlines()[0].strip() != AVD_NAME:
            raise SystemExit('This port belongs to another virtual device. It was not stopped.')
        print(adb('emu', 'kill').stdout.strip(), flush=True)
        print('Closing the Tinkerbean test phone. Its app progress is kept.', flush=True)
        return
    if args.build:
        subprocess.run(['npm.cmd', 'run', 'android:build'], cwd=ROOT, env=env, check=True)
    if not args.headless:
        show_phone_window()
    apk = ROOT / 'downloads/Tinkerbean-Pocket-0.1.0-debug.apk'
    if not apk.exists():
        raise SystemExit('Build the app first: npm run android:build')
    if not (TOOLS / 'avd' / (AVD_NAME + '.avd') / 'config.ini').exists():
        raise SystemExit('Run python scripts/setup_android_emulator.py first.')
    state = adb('get-state', check=False, timeout=10)
    if state.returncode != 0 or state.stdout.strip() != 'device':
        # Never install into someone else's phone or an unrelated virtual device on this port.
        devices = subprocess.run([str(sdk / 'platform-tools/adb.exe'), 'devices'], env=env,
                                 creationflags=FLAGS, capture_output=True, text=True, check=True).stdout
        if SERIAL in devices:
            raise SystemExit('The emulator port is occupied by an offline device. Close it before retrying.')
        command = [str(sdk / 'emulator/emulator.exe'), '-avd', AVD_NAME, '-port', '5580', '-accel', 'on',
                   '-no-boot-anim', '-no-audio', '-gpu', 'auto', '-no-snapshot', '-no-metrics']
        if args.headless:
            command.append('-no-window')
        log = (TOOLS / 'emulator.log').open('a', encoding='utf-8')
        subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=log, creationflags=FLAGS)
        print('Booting your Android test phone...', flush=True)
    deadline = time.monotonic() + 240
    while time.monotonic() < deadline:
        booted = adb('shell', 'getprop', 'sys.boot_completed', timeout=10, check=False)
        if booted.returncode == 0 and booted.stdout.strip() == '1':
            break
        time.sleep(2)
    else:
        raise SystemExit('The virtual phone did not finish booting. See .local/android-tools/emulator.log')
    name = adb('emu', 'avd', 'name').stdout.splitlines()[0].strip()
    if name != AVD_NAME:
        raise SystemExit('This is not the Tinkerbean test device. Nothing was installed.')
    adb('shell', 'input', 'keyevent', 'KEYCODE_WAKEUP')
    adb('shell', 'wm', 'dismiss-keyguard', check=False)
    print('Updating Tinkerbean in the emulator (keeping its saved progress)...', flush=True)
    print(adb('install', '-r', str(apk), timeout=120).stdout.strip(), flush=True)
    adb('shell', 'am', 'force-stop', APP_ID)
    print(adb('shell', 'am', 'start', '-n', APP_ID + '/.MainActivity').stdout.strip(), flush=True)
    print('Tinkerbean is running on ' + SERIAL + '. Your physical phone was not used.', flush=True)
    if not args.headless:
        if show_phone_window():
            print('Your Android phone window is now in front.', flush=True)
        else:
            print('Select Android Emulator on the taskbar to see your phone window.', flush=True)


if __name__ == '__main__':
    main()
