"""Documented Sign in with ChatGPT flow; no API-key fallback or browser-token extraction."""
import asyncio
import base64
import hashlib
import json
import os
from pathlib import Path
import secrets
import time
from urllib.parse import urlencode
import uuid

import httpx
import jwt
import keyring
from cryptography.fernet import Fernet

AUTH_ROOT = "https://auth.openai.com"
TOKEN_URL = AUTH_ROOT + "/api/accounts/oauth/token"
RESOURCE = "https://api.openai.com/v1"
SCOPE = "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"
SERVICE = "Tinkerbean.ChatGPT"
DATA = Path(os.environ.get("TINKERBEAN_DATA_DIR", Path(__file__).resolve().parent.parent / ".local"))


def credential_path(client_id):
    return DATA / "credentials" / (hashlib.sha256(client_id.encode()).hexdigest() + ".enc")


def save_credential(client_id, tokens):
    """Keep only a short encryption key in OS keyring (Windows has small blob limits)."""
    key = keyring.get_password(SERVICE, client_id)
    if not key:
        key = Fernet.generate_key().decode()
        keyring.set_password(SERVICE, client_id, key)
    encrypted = Fernet(key.encode()).encrypt(json.dumps(tokens).encode())
    path = credential_path(client_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_bytes(encrypted)
    temp.replace(path)


def delete_credential(client_id):
    path = credential_path(client_id)
    path.unlink(missing_ok=True)
    if keyring.get_password(SERVICE, client_id):
        keyring.delete_password(SERVICE, client_id)


class SignInError(Exception):
    pass


class ChatGPTConnection:
    def __init__(self):
        self.pending = None
        self.last_error = None
        self.lock = asyncio.Lock()
        self._discovery = None

    def metadata(self):
        path = DATA / "connection.json"
        if not path.exists():
            return {"host_id": "urn:uuid:" + str(uuid.uuid4())}
        return json.loads(path.read_text("utf-8"))

    def save_metadata(self, value):
        DATA.mkdir(parents=True, exist_ok=True)
        path = DATA / "connection.json"
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(value), "utf-8")
        temp.replace(path)

    def credential(self, meta=None):
        meta = meta or self.metadata()
        if not meta.get("client_id"):
            return None
        try:
            path = credential_path(meta["client_id"])
            if not path.exists():
                return None
            key = keyring.get_password(SERVICE, meta["client_id"])
            if not key:
                raise ValueError("Credential encryption key unavailable")
            return json.loads(Fernet(key.encode()).decrypt(path.read_bytes()))
        except Exception:
            raise SignInError("Your operating system’s credential store is unavailable. ChatGPT stays disconnected.") from None

    def status(self):
        meta = self.metadata()
        try:
            cred = self.credential(meta)
            connected = bool(cred and "chatgpt.tokens.use.direct" in cred.get("scope", "").split())
            return {"connected": connected, "email": meta.get("email") if connected else None,
                    "pending": bool(self.pending and self.pending["expires"] > time.time()), "error": self.last_error,
                    "uses_subscription": True}
        except SignInError as error:
            return {"connected": False, "pending": False, "error": str(error), "uses_subscription": True}

    async def discovery(self):
        if self._discovery is None:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(AUTH_ROOT + "/.well-known/openid-configuration")
                response.raise_for_status()
                self._discovery = response.json()
        return self._discovery

    def begin(self, origin):
        meta = self.metadata()
        self.save_metadata(meta)
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        self.pending = {"state": secrets.token_urlsafe(32), "nonce": secrets.token_urlsafe(32),
                        "verifier": verifier, "redirect": "http://127.0.0.1:8741/auth/callback",
                        "expires": time.time() + 600, "client_id": meta.get("client_id"), "origin": origin}
        self.last_error = None
        params = dict(client_id=meta.get("client_id", "dynamic_agent_client"), ext_agent_host_id=meta["host_id"],
                      response_type="code", redirect_uri=self.pending["redirect"], scope=SCOPE, resource=RESOURCE,
                      state=self.pending["state"], nonce=self.pending["nonce"], code_challenge_method="S256", code_challenge=challenge)
        if not meta.get("client_id"):
            params["agent_name_hint"] = "Tinkerbean"
        elif meta.get("email"):
            params["login_hint"] = meta["email"]
        return AUTH_ROOT + "/api/accounts/authorize?" + urlencode(params)

    async def finish(self, query):
        pending = self.pending
        if not pending or pending["expires"] < time.time() or not secrets.compare_digest(query.get("state", ""), pending["state"]):
            raise SignInError("This sign-in has expired or doesn’t match. Return to Tinkerbean and start again.")
        self.pending = None
        if query.get("error"):
            raise SignInError("ChatGPT sign-in wasn’t completed. You can keep learning and connect later.")
        client_id = query.get("client_id") or pending.get("client_id")
        if not client_id or client_id == "dynamic_agent_client" or not query.get("code"):
            raise SignInError("OpenAI didn’t finish registering this local app. Your account may not have access to this connection yet.")
        if pending.get("client_id") and pending["client_id"] != client_id:
            raise SignInError("The returned connection did not match this account. Please start sign-in again.")
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(TOKEN_URL, data={"grant_type": "authorization_code", "client_id": client_id,
                "code": query["code"], "code_verifier": pending["verifier"], "redirect_uri": pending["redirect"], "resource": RESOURCE})
        if response.status_code != 200:
            raise SignInError("OpenAI couldn’t complete the connection. Return to Tinkerbean and try signing in again.")
        tokens = response.json()
        discovery = await self.discovery()
        jwks_uri = discovery.get("jwks_uri", "")
        if not jwks_uri.startswith(AUTH_ROOT + "/"):
            raise SignInError("OpenAI’s identity verification configuration was unexpected.")

        def verify():
            key = jwt.PyJWKClient(jwks_uri).get_signing_key_from_jwt(tokens.get("id_token", ""))
            return jwt.decode(tokens["id_token"], key.key, algorithms=["RS256", "ES256"], audience=client_id,
                              issuer=AUTH_ROOT, options={"require": ["exp", "iss", "aud", "sub", "nonce"]})
        try:
            claims = await asyncio.to_thread(verify)
        except Exception:
            raise SignInError("ChatGPT’s identity response could not be verified. Nothing was connected.") from None
        if not secrets.compare_digest(str(claims["nonce"]), pending["nonce"]):
            raise SignInError("ChatGPT’s identity response did not match this sign-in.")
        meta = self.metadata()
        if pending.get("client_id") and meta.get("subject") != claims["sub"]:
            raise SignInError("This connection belongs to another account. Disconnect it before adding a different account.")
        if "chatgpt.tokens.use.direct" not in tokens.get("scope", "").split():
            raise SignInError("Sign-in succeeded, but permission to use your ChatGPT plan wasn’t granted. Try again and review that permission.")
        tokens["expires_at"] = time.time() + tokens.get("expires_in", 3600)
        try:
            save_credential(client_id, tokens)
        except Exception:
            raise SignInError("Tinkerbean couldn’t save the connection in your operating system’s credential store.") from None
        self.save_metadata({"host_id": meta["host_id"], "client_id": client_id,
                            "subject": claims["sub"], "email": claims.get("email", "ChatGPT account")})
        self.last_error = None
        return pending["origin"]

    async def access_token(self):
        async with self.lock:
            meta = self.metadata()
            tokens = self.credential(meta)
            if not tokens:
                raise SignInError("Connect your ChatGPT plan in Settings to talk with Bean. The lesson’s built-in hints are always available.")
            if "chatgpt.tokens.use.direct" not in tokens.get("scope", "").split():
                raise SignInError("Please reconnect and allow Tinkerbean to use your ChatGPT plan.")
            if tokens.get("expires_at", 0) > time.time() + 90:
                return tokens["access_token"]
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(TOKEN_URL, data={"grant_type": "refresh_token", "client_id": meta["client_id"],
                    "refresh_token": tokens.get("refresh_token", ""), "resource": RESOURCE})
            if response.status_code != 200:
                raise SignInError("Your ChatGPT connection needs a fresh sign-in. Open Settings to reconnect.")
            replacement = response.json()
            tokens.update(replacement)
            tokens["expires_at"] = time.time() + replacement.get("expires_in", 3600)
            try:
                save_credential(meta["client_id"], tokens)
            except Exception:
                raise SignInError("Your renewed connection could not be saved safely. Please reconnect in Settings.") from None
            return tokens["access_token"]

    async def disconnect(self):
        meta = self.metadata()
        tokens = self.credential(meta)
        revoked = True
        if tokens:
            revoked = False
            try:
                discovery = await self.discovery()
                endpoint = discovery.get("revocation_endpoint", "")
                if endpoint.startswith(AUTH_ROOT + "/"):
                    async with httpx.AsyncClient(timeout=10) as client:
                        response = await client.post(endpoint, data={"token": tokens.get("refresh_token", ""),
                            "token_type_hint": "refresh_token", "client_id": meta["client_id"]})
                        revoked = response.status_code == 200
            except (httpx.HTTPError, ValueError):
                pass
            delete_credential(meta["client_id"])
        self.pending = None
        self.last_error = None
        self.save_metadata({"host_id": meta["host_id"]})
        return {"revoked": revoked, "message": "Disconnected." if revoked else "Disconnected locally. Remote revocation could not be confirmed; disconnect Tinkerbean in ChatGPT Settings too."}


connection = ChatGPTConnection()
