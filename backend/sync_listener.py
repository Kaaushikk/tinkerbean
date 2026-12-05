"""A paired-phone listener for progress and Python exercises over pinned HTTPS."""
import base64
from datetime import datetime, timedelta, timezone
from hmac import compare_digest
from ipaddress import IPv4Address, IPv4Network
import json
import os
from pathlib import Path
import secrets
import socket
from threading import RLock, Thread
import time

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from fastapi import FastAPI, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool
import uvicorn

from .progress_sync import PocketUpload, exchange_progress

PORT = 8742
MAX_UPLOAD = 2_000_000
LAN = tuple(IPv4Network(value) for value in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'))
DATA = Path(os.environ.get('TINKERBEAN_DATA_DIR', Path(__file__).resolve().parent.parent / '.local')) / 'pocket-sync'


def private_address(value):
    try:
        address = IPv4Address(value)
    except ValueError:
        return False
    return any(address in network for network in LAN)


def laptop_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
            route.connect(('192.0.2.1', 9))  # Inspect the default route without sending a packet.
            candidate = route.getsockname()[0]
            if private_address(candidate):
                return candidate
    except OSError:
        pass
    return ''


def certificate():
    cert_path, key_path = DATA / 'certificate.pem', DATA / 'private-key.pem'
    if not (cert_path.exists() and key_path.exists()):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'Tinkerbean Pocket Sync')])
        now = datetime.now(timezone.utc)
        cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(key.public_key())
                .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(days=1))
                .not_valid_after(now + timedelta(days=3650)).sign(key, hashes.SHA256()))
        key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                               serialization.NoEncryption()))
        cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    cert = x509.load_pem_x509_certificate(cert_path.read_bytes())
    return cert_path, key_path, cert.fingerprint(hashes.SHA256()).hex()


class SyncListener:
    def __init__(self):
        self.lock = RLock()
        self.server = None
        self.thread = None
        self.token = None
        self.pin = None
        self.config = DATA / 'token'
        self.app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
        self.app.add_api_route('/sync', self.sync, methods=['POST'])

    @property
    def active(self):
        return bool(self.token and self.server and self.server.started and self.thread and self.thread.is_alive())

    async def read_paired_body(self, request: Request, limit=MAX_UPLOAD):
        peer = request.client.host if request.client else ''
        authorization = request.headers.get('authorization', '')
        token = self.token
        if (peer != '127.0.0.1' and not private_address(peer)) or not token or not compare_digest(
            authorization.encode(), ('Bearer ' + token).encode()
        ):
            raise HTTPException(401, 'Pair this phone with the laptop again.')
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > limit:
                raise HTTPException(413, 'This request is too large.')
            body.extend(chunk)
        return body

    async def sync(self, request: Request):
        body = await self.read_paired_body(request)
        try:
            upload = PocketUpload.model_validate_json(body)
            return await run_in_threadpool(exchange_progress, upload)
        except ValidationError:
            raise HTTPException(422, 'This phone and laptop use different sync formats.') from None
        except ValueError as error:
            raise HTTPException(422, str(error)) from None

    def start(self, token):
        with self.lock:
            if self.active:
                return
            DATA.mkdir(parents=True, exist_ok=True)
            cert, key, pin = certificate()
            listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                listener.bind(('0.0.0.0', PORT))
                listener.listen(16)
                config = uvicorn.Config(self.app, log_level='warning', access_log=False, proxy_headers=False,
                                        ssl_certfile=str(cert), ssl_keyfile=str(key), limit_concurrency=12)
                config.load()
            except BaseException:
                listener.close()
                raise
            self.server = uvicorn.Server(config)
            self.token, self.pin = token, pin
            self.thread = Thread(target=self.server.run, kwargs={'sockets': [listener]}, daemon=True)
            self.thread.start()
            deadline = time.monotonic() + 4
            while self.thread.is_alive() and not self.server.started and time.monotonic() < deadline:
                time.sleep(0.02)
            if not self.active:
                self.stop()
                raise OSError('The sync listener did not start.')

    def resume(self):
        if self.config.exists():
            self.start(self.config.read_text('ascii').strip())

    def enable(self, host):
        host = host or laptop_address()
        if not private_address(host):
            raise ValueError('Enter the laptop’s private Wi-Fi IPv4 address, such as 192.168.1.20.')
        with self.lock:
            self.start(self.config.read_text('ascii').strip() if self.config.exists() else secrets.token_hex(32))
            self.config.write_text(self.token, 'ascii')
            data = json.dumps({'host': host, 'token': self.token, 'pin': self.pin}, separators=(',', ':'))
            return 'tinkerbean-sync:v1:' + base64.urlsafe_b64encode(data.encode()).decode().rstrip('=')

    def stop(self):
        with self.lock:
            self.token = None
            if self.server:
                self.server.should_exit = True
            if self.thread:
                self.thread.join(timeout=2)

    def disable(self):
        with self.lock:
            self.stop()
            self.config.unlink(missing_ok=True)


sync_listener = SyncListener()
