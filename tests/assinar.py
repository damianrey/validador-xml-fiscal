"""Assinador XMLDSig de teste (enveloped, C14N 1.0), escrito à mão e INDEPENDENTE de src/.

Produz o mesmo formato da SEFAZ: <Signature xmlns=dsig> sem prefixo, filha de NFe/CTe,
logo após infNFe/infCte.
"""
from __future__ import annotations

import base64
import hashlib

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from lxml import etree

from tests.pki import Pki

DS = "http://www.w3.org/2000/09/xmldsig#"
C14N = "http://www.w3.org/TR/2001/REC-xml-c14n-20010315"
ALGOS = {
    "sha1": ("http://www.w3.org/2000/09/xmldsig#rsa-sha1",
             "http://www.w3.org/2000/09/xmldsig#sha1", hashes.SHA1, hashlib.sha1),
    "sha256": ("http://www.w3.org/2001/04/xmldsig-more#rsa-sha256",
               "http://www.w3.org/2001/04/xmlenc#sha256", hashes.SHA256, hashlib.sha256),
}


def _e(pai, nome, texto=None, **attrs):
    el = etree.SubElement(pai, f"{{{DS}}}{nome}", **attrs)
    if texto is not None:
        el.text = texto
    return el


def _c14n(el: etree._Element) -> bytes:
    """C14N 1.0 de uma cópia solta: o libxml2 2.11 emite xmlns="" espúrio em subárvores."""
    return etree.tostring(etree.fromstring(etree.tostring(el)), method="c14n", with_comments=False)


def assinar_elemento(doc: etree._Element, pki: Pki, algoritmo: str = "sha1",
                     prefixo: str | None = None) -> str:
    """Assina doc (NFe/CTe) in place e devolve o DigestValue (base64)."""
    alg_sig, alg_dig, h_cls, h_lib = ALGOS[algoritmo]
    inf = next(c for c in doc if etree.QName(c).localname in ("infNFe", "infCte", "infProt"))
    sig = etree.Element(f"{{{DS}}}Signature", nsmap={prefixo: DS})
    inf.addnext(sig)
    si = _e(sig, "SignedInfo")
    _e(si, "CanonicalizationMethod", Algorithm=C14N)
    _e(si, "SignatureMethod", Algorithm=alg_sig)
    ref = _e(si, "Reference", URI="#" + inf.get("Id"))
    tr = _e(ref, "Transforms")
    _e(tr, "Transform", Algorithm=f"{DS}enveloped-signature")
    _e(tr, "Transform", Algorithm=C14N)
    _e(ref, "DigestMethod", Algorithm=alg_dig)
    digest = base64.b64encode(h_lib(_c14n(inf)).digest()).decode()
    _e(ref, "DigestValue", digest)
    sv = _e(sig, "SignatureValue", "")
    valor = pki.folha_chave.sign(_c14n(si), padding.PKCS1v15(), h_cls())
    sv.text = base64.b64encode(valor).decode()
    ki = _e(sig, "KeyInfo")
    x = _e(ki, "X509Data")
    der = pki.folha.public_bytes(serialization.Encoding.DER)
    _e(x, "X509Certificate", base64.b64encode(der).decode())
    return digest


def assinar_xml(xml: bytes, pki: Pki, *, algoritmo: str = "sha1",
                prefixo: str | None = None) -> bytes:
    raiz = etree.fromstring(xml)
    doc = raiz if etree.QName(raiz).localname in ("NFe", "CTe") else next(
        c for c in raiz.iter() if etree.QName(c).localname in ("NFe", "CTe"))
    assinar_elemento(doc, pki, algoritmo, prefixo)
    return b'<?xml version="1.0" encoding="UTF-8"?>' + etree.tostring(raiz)
