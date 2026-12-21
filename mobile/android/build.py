"""Package a prepared offline player with the stock Android SDK. No Gradle needed."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / 'build'
MANIFEST = HERE / 'AndroidManifest.xml'
ANDROID_XML = '{http://schemas.android.com/apk/res/android}'
MIN_SDK = ElementTree.parse(MANIFEST).find('uses-sdk').get(ANDROID_XML + 'minSdkVersion')


def run(*args):
    subprocess.run(args, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web-root', type=Path, default=OUTPUT / 'www')
    parser.add_argument('--output', type=Path, default=OUTPUT / 'SipAcademy-debug.apk')
    parser.add_argument('--debug-keystore', type=Path,
                        default=Path.home() / '.android' / 'sip-academy-debug.keystore')
    args = parser.parse_args()
    web = args.web_root.resolve()
    if not (web / 'index.html').is_file() or not (web / 'icon-512.png').is_file():
        parser.error(f'Build the mobile player first. Missing index.html or icon-512.png in {web}')
    sdk = Path(os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT', ''))
    android = sdk / 'platforms/android-36/android.jar'
    tools = sdk / 'build-tools/36.0.0'
    if not android.is_file() or not tools.is_dir():
        parser.error('Set ANDROID_HOME to an Android SDK with platform 36 and build tools 36.0.0')
    output = args.output.resolve()
    if web in output.parents:
        parser.error('Choose an APK destination outside the web assets')
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        shutil.copytree(HERE / 'res', tmp / 'res')
        icons = tmp / 'res/drawable-nodpi'
        icons.mkdir()
        shutil.copyfile(web / 'icon-512.png', icons / 'spritz.png')
        shutil.copytree(web, tmp / 'assets/www')
        package = tmp / 'unsigned.apk'
        run(tools / 'aapt2', 'compile', '--dir', tmp / 'res', '-o', tmp / 'res.zip')
        run(tools / 'aapt2', 'link', '-I', android, '--manifest', MANIFEST, '--java', tmp / 'gen',
            '-A', tmp / 'assets', '-o', package, tmp / 'res.zip')

        classes = tmp / 'classes'
        classes.mkdir()
        run('java', '-m', 'jdk.compiler/com.sun.tools.javac.Main', '-source', '8', '-target', '8',
            '-Xlint:-options', '-encoding', 'UTF-8', '-bootclasspath', android,
            '-classpath', tools / 'core-lambda-stubs.jar', '-d', classes,
            *(HERE / 'src').rglob('*.java'), *(tmp / 'gen').rglob('*.java'))
        run(tools / 'd8', '--min-api', MIN_SDK, '--lib', android, '--output', tmp,
            *classes.rglob('*.class'))
        with ZipFile(package, 'a') as apk:
            apk.write(tmp / 'classes.dex', 'classes.dex')
        aligned = tmp / 'aligned.apk'
        run(tools / 'zipalign', '4', package, aligned)

        # Use a device-local test key, never a production signing key.
        key = args.debug_keystore.expanduser()
        if not key.exists():
            key.parent.mkdir(parents=True, exist_ok=True)
            run('keytool', '-genkeypair', '-keystore', key, '-storepass', 'android',
                '-keypass', 'android', '-alias', 'androiddebugkey', '-keyalg', 'RSA',
                '-keysize', '2048', '-validity', '10000', '-dname', 'CN=Android Debug,O=Android,C=US')
        signed = tmp / 'signed.apk'
        run(tools / 'apksigner', 'sign', '--ks', key, '--ks-key-alias', 'androiddebugkey',
            '--ks-pass', 'pass:android', '--v4-signing-enabled', 'false', '--out', signed, aligned)
        run(tools / 'apksigner', 'verify', '--verbose', signed)
        run(tools / 'zipalign', '-c', '4', signed)
        with ZipFile(signed) as apk:
            for path in web.rglob('*'):
                if path.is_file():
                    name = 'assets/www/' + path.relative_to(web).as_posix()
                    if apk.read(name) != path.read_bytes():
                        raise ValueError(f'Packaged asset mismatch for {name}')
        shutil.copyfile(signed, output)
    print(f'Verified {output}')


if __name__ == '__main__':
    main()
