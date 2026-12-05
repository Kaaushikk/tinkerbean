"""Install one reusable Android 16 test phone, without Android Studio or system changes."""
from pathlib import Path
import subprocess
from android_device import AVD_NAME, IMAGE, TOOLS, FLAGS, toolchain


def main():
    sdk, env = toolchain()
    manager = sdk / 'cmdline-tools/19.0/bin/sdkmanager.bat'
    log_path = TOOLS / 'emulator-setup.log'
    packages = []
    if not (sdk / 'emulator/emulator.exe').exists():
        packages.append('emulator')
    if not (sdk / 'system-images/android-36/google_apis/x86_64/system.img').exists():
        packages.append(IMAGE)
    if packages:
        print('Downloading the Android Emulator and Android 16 system image. First setup is several GB.', flush=True)
        print('Download log: ' + str(log_path), flush=True)
        with log_path.open('a', encoding='utf-8') as log:
            result = subprocess.run([str(manager), '--sdk_root=' + str(sdk), *packages], input='y\n' * 50,
                                    text=True, env=env, creationflags=FLAGS, stdout=log, stderr=log)
        if result.returncode:
            raise SystemExit('Android download failed. See ' + str(log_path))
    emulator = sdk / 'emulator/emulator.exe'
    if not emulator.exists() or not (sdk / 'system-images/android-36/google_apis/x86_64/system.img').exists():
        raise SystemExit('Android packages are incomplete. See ' + str(log_path))
    acceleration = subprocess.run([str(emulator), '-accel-check'], env=env, creationflags=FLAGS,
                                  capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30)
    print(acceleration.stdout.strip(), flush=True)
    if acceleration.returncode:
        print(acceleration.stderr.strip(), flush=True)
        raise SystemExit('Hardware acceleration is unavailable. Enable Windows Hypervisor Platform before starting this emulator. No Windows features were changed.')
    avd = TOOLS / 'avd' / (AVD_NAME + '.avd')
    if not (avd / 'config.ini').exists():
        print('Creating a reusable Pixel-style Android 16 test phone...', flush=True)
        subprocess.run([str(sdk / 'cmdline-tools/19.0/bin/avdmanager.bat'), 'create', 'avd', '-n', AVD_NAME,
                        '-k', IMAGE, '-d', 'pixel_5', '-p', str(avd)], input='no\n', text=True,
                       env=env, creationflags=FLAGS, check=True)
        config = avd / 'config.ini'
        # Keep the virtual phone modest enough to coexist with the local development services.
        settings = dict((part.strip() for part in line.split('=', 1)) for line in config.read_text('utf-8').splitlines() if '=' in line)
        settings.update({'hw.ramSize': '3072', 'hw.cpu.ncore': '4', 'disk.dataPartition.size': '4G',
                         'hw.keyboard': 'yes', 'showDeviceFrame': 'no', 'hw.gpu.enabled': 'yes',
                         'hw.gpu.mode': 'auto', 'avd.ini.displayname': 'Tinkerbean · Android 16'})
        config.write_text('\n'.join(f'{key}={value}' for key, value in settings.items()) + '\n', 'utf-8')
    print('Reusable Android test phone ready: ' + AVD_NAME, flush=True)


if __name__ == '__main__':
    main()
