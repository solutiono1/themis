"""The database connection must refuse a server it cannot verify."""

import datetime
import ipaddress
import socket
import ssl
import threading

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from app.config import settings
from app.storage.store import _SUPABASE_CA_FILE, build_db_ssl_context

REMOTE = "aws-0-eu-west-1.pooler.supabase.com"


def _issue(name, issuer_name, issuer_key, key, *, is_ca, san=None):
    now = datetime.datetime.now(datetime.timezone.utc)
    builder = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)]))
        .issuer_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, issuer_name)]))
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=1))
        .add_extension(x509.BasicConstraints(ca=is_ca, path_length=None), critical=True)
    )
    if san:
        builder = builder.add_extension(x509.SubjectAlternativeName(san), critical=False)
    return builder.sign(issuer_key, hashes.SHA256())


@pytest.fixture
def tls_server(tmp_path):
    """A TLS server whose certificate comes from a private CA, valid for 127.0.0.1 only."""
    ca_key, key = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1())
    ca = _issue("Test CA", "Test CA", ca_key, ca_key, is_ca=True)
    san = [x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
    cert = _issue("db", "Test CA", ca_key, key, is_ca=False, san=san)
    pem = serialization.Encoding.PEM
    (tmp_path / "ca.pem").write_bytes(ca.public_bytes(pem))
    (tmp_path / "server.pem").write_bytes(
        cert.public_bytes(pem)
        + key.private_bytes(
            pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
        )
    )
    server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server_ctx.load_cert_chain(tmp_path / "server.pem")
    listener = socket.create_server(("127.0.0.1", 0))

    def serve() -> None:
        while True:
            try:
                conn, _ = listener.accept()
            except OSError:
                return
            try:
                server_ctx.wrap_socket(conn, server_side=True).close()
            except OSError:
                conn.close()

    threading.Thread(target=serve, daemon=True).start()
    yield listener.getsockname()[1], tmp_path / "ca.pem"
    listener.close()


def _handshake(port: int, server_hostname: str) -> None:
    context = build_db_ssl_context(REMOTE, "require")
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
        context.wrap_socket(raw, server_hostname=server_hostname).close()


def test_unknown_server_is_refused(tls_server) -> None:
    with pytest.raises(ssl.SSLCertVerificationError):
        _handshake(tls_server[0], "127.0.0.1")


def test_configured_ca_is_accepted_but_the_hostname_must_match(tls_server, monkeypatch) -> None:
    port, ca_file = tls_server
    monkeypatch.setattr(settings, "database_ssl_root_cert", str(ca_file))
    _handshake(port, "127.0.0.1")
    with pytest.raises(ssl.SSLCertVerificationError):
        _handshake(port, "other.example")


def test_insecure_switch_is_explicit(tls_server, monkeypatch) -> None:
    monkeypatch.setattr(settings, "database_ssl_insecure", True)
    _handshake(tls_server[0], "other.example")


@pytest.mark.parametrize("sslmode", ["", "prefer", "require", "verify-ca", "verify-full"])
def test_public_hosts_are_always_verified(sslmode) -> None:
    context = build_db_ssl_context(REMOTE, sslmode)
    assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname


def test_plain_connections_are_for_private_hosts_only() -> None:
    for host in ("localhost", "127.0.0.1", "postgres.railway.internal", "db"):
        assert build_db_ssl_context(host, "") is None
    with pytest.raises(ValueError, match="turns TLS off"):
        build_db_ssl_context(REMOTE, "disable")


def test_bundled_supabase_cas_are_current() -> None:
    certs = x509.load_pem_x509_certificates(_SUPABASE_CA_FILE.read_bytes())
    assert len(certs) == 2
    now = datetime.datetime.now(datetime.timezone.utc)
    assert all(cert.not_valid_after_utc > now for cert in certs)
