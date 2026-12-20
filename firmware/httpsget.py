#!/usr/bin/env python3
"""HTTPS-Downloads des Patchers (patcher.py, naminstaller.py) mit Zertifikaten, die ueberall da sind.

Python bringt keine eigenen Wurzelzertifikate mit: auf dem Mac findet weder das Python von python.org
(ohne "Install Certificates.command") noch die gebaute .app welche, und das Linux-Programm sucht sie
nur dort, wo sie auf dem Baurechner lagen - jeder Download endet dann mit CERTIFICATE_VERIFY_FAILED
(GitHub-Issue 2). Darum zusaetzlich zu denen des Systems (Windows-Speicher, SSL_CERT_FILE) die von
certifi laden (im gebauten Programm immer dabei, siehe tools/patcher_exe.py) und die Sammeldatei des
Systems. Geprueft wird immer, abgeschaltet wird die Pruefung nie."""
import os, ssl, sys, urllib.request

SYSTEM_FILES = ('/etc/ssl/cert.pem',                      # macOS, Alpine, Arch
                '/etc/ssl/certs/ca-certificates.crt',     # Debian, Ubuntu
                '/etc/pki/tls/certs/ca-bundle.crt')       # Fedora, RHEL


def bundles():
    """Vorhandene Zertifikatsdateien, die zusaetzlich geladen werden."""
    files = []
    try:
        import certifi
        files.append(certifi.where())
    except ImportError:   # Quellcode-Version ohne certifi
        pass
    if sys.platform != 'win32':
        files += SYSTEM_FILES
    return [f for f in files if os.path.isfile(f)]


def context():
    ctx = ssl.create_default_context()
    for f in bundles():
        try:
            ctx.load_verify_locations(cafile=f)
        except (OSError, ssl.SSLError):   # unlesbare Datei: die uebrigen reichen
            pass
    return ctx


def urlopen(req, timeout):
    return urllib.request.urlopen(req, timeout=timeout, context=context())
