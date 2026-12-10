"""
HTTPS for the installable app (PWA).

Chrome installs web apps only from secure (https) addresses. This module keeps a
small private certificate authority in ./certs and issues a certificate for the
PC's current LAN address on every start.

The CA is name-constrained to private network addresses (192.168.x.x, 10.x.x.x,
172.16-31.x.x, 127.0.0.1), so once its certificate is installed on the phone it
cannot be used to vouch for any internet site.

Files:
  certs/ca.crt      install this one on the phone (served at http://<pc>:8765/ca.crt)
  certs/ca.key      keep private, never copy it anywhere
  certs/server.*    re-issued automatically
"""
import datetime
import ipaddress
import ssl
from pathlib import Path

try:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
    AVAILABLE = True
    IMPORT_ERROR = None
except ImportError as e:
    AVAILABLE = False
    IMPORT_ERROR = str(e)

PRIVATE_NETS = ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8"]


def _now():
    return datetime.datetime.now(datetime.timezone.utc)


def _write_key(path, key):
    path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))


def _ca(folder):
    crt, key = folder / "ca.crt", folder / "ca.key"
    if crt.exists() and key.exists():
        return (x509.load_pem_x509_certificate(crt.read_bytes()),
                serialization.load_pem_private_key(key.read_bytes(), None))
    k = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Sim CarPlay local CA"),
                      x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Sim CarPlay")])
    c = (x509.CertificateBuilder()
         .subject_name(name).issuer_name(name)
         .public_key(k.public_key())
         .serial_number(x509.random_serial_number())
         .not_valid_before(_now() - datetime.timedelta(days=1))
         .not_valid_after(_now() + datetime.timedelta(days=3650))
         .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
         .add_extension(x509.KeyUsage(digital_signature=True, key_cert_sign=True, crl_sign=True,
                                      content_commitment=False, key_encipherment=False, data_encipherment=False,
                                      key_agreement=False, encipher_only=False, decipher_only=False), critical=True)
         .add_extension(x509.NameConstraints(
             permitted_subtrees=[x509.IPAddress(ipaddress.ip_network(n)) for n in PRIVATE_NETS]
                                + [x509.DNSName("localhost")],
             excluded_subtrees=None), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(k.public_key()), critical=False)
         .sign(k, hashes.SHA256()))
    _write_key(key, k)
    crt.write_bytes(c.public_bytes(serialization.Encoding.PEM))
    return c, k


def _leaf(folder, ca_crt, ca_key, ips):
    k = ec.generate_private_key(ec.SECP256R1())
    alt = [x509.IPAddress(ipaddress.ip_address(ip)) for ip in ips] + [x509.DNSName("localhost")]
    c = (x509.CertificateBuilder()
         .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, ips[0])]))
         .issuer_name(ca_crt.subject)
         .public_key(k.public_key())
         .serial_number(x509.random_serial_number())
         .not_valid_before(_now() - datetime.timedelta(days=1))
         .not_valid_after(_now() + datetime.timedelta(days=390))   # browsers refuse > 398 days
         .add_extension(x509.SubjectAlternativeName(alt), critical=False)
         .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
         .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False)
         .sign(ca_key, hashes.SHA256()))
    _write_key(folder / "server.key", k)
    # full chain: leaf + CA
    (folder / "server.crt").write_bytes(c.public_bytes(serialization.Encoding.PEM)
                                        + ca_crt.public_bytes(serialization.Encoding.PEM))


def ssl_context(folder, ips):
    """Make sure the CA exists, issue a cert for these IPs, return an SSLContext."""
    folder.mkdir(exist_ok=True)
    ca_crt, ca_key = _ca(folder)
    ips = [ip for ip in dict.fromkeys(ips + ["127.0.0.1"]) if ip]
    _leaf(folder, ca_crt, ca_key, ips)
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ctx.load_cert_chain(folder / "server.crt", folder / "server.key")
    return ctx


def ca_path(folder):
    return Path(folder) / "ca.crt"
