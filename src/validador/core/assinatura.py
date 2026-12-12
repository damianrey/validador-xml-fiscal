"""Verificação offline de assinatura XMLDSig (enveloped, C14N 1.0) de NF-e/CT-e.

Só verifica integridade: digest do elemento assinado e SignatureValue com a chave do
certificado embutido. Validade/titular/cadeia do certificado ficam em `certificado.py`.
"""
from __future__ import annotations

import base64
import binascii
import re
from copy import deepcopy
from dataclasses import dataclass

from cryptography import x509
from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from lxml import etree

from .achado import Achado, Camada, Severidade
from .deteccao import InfoDocumento, TipoDocumento

DSIG = "http://www.w3.org/2000/09/xmldsig#"
FONTE = "MOC 7.0 – assinatura digital (código a confirmar no MOC)"
C14N = "http://www.w3.org/TR/2001/REC-xml-c14n-20010315"
ENVELOPED = f"{DSIG}enveloped-signature"
_SIGNATURE_ALGS = {
    f"{DSIG}rsa-sha1": hashes.SHA1,
    "http://www.w3.org/2001/04/xmldsig-more#rsa-sha256": hashes.SHA256,
}
_DIGEST_ALGS = {
    f"{DSIG}sha1": hashes.SHA1,
    "http://www.w3.org/2001/04/xmlenc#sha256": hashes.SHA256,
}


@dataclass
class ResultadoAssinatura:
    presente: bool = False
    integra: bool = False
    digest_informado: str | None = None
    digest_calculado: str | None = None
    certificado: x509.Certificate | None = None


class _Estrutura(Exception):
    """Estrutura/algoritmo da assinatura fora do padrão (vira 298)."""


def canonico(el: etree._Element) -> bytes:
    """C14N 1.0 (sem comentários) de `el` no contexto de seus ancestrais.

    O libxml2 2.11 emite `xmlns=""` espúrio ao canonicalizar subárvores in-tree; por isso
    canonicaliza-se uma cópia solta que mantém todos os namespaces em escopo.
    """
    copia = etree.Element(el.tag, attrib=dict(el.attrib), nsmap=el.nsmap)
    copia.text = el.text
    for filho in el:
        copia.append(deepcopy(filho))
    return etree.tostring(copia, method="c14n", with_comments=False)


def _b64(texto: str | None, o_que: str) -> bytes:
    if texto is None or not texto.strip():
        raise _Estrutura(f"{o_que} ausente ou vazio")
    try:
        return base64.b64decode(re.sub(r"\s+", "", texto), validate=True)
    except (binascii.Error, ValueError) as e:
        raise _Estrutura(f"{o_que} não é base64 válido") from e


def _filho(pai: etree._Element, nome: str) -> etree._Element:
    el = pai.find(f"{{{DSIG}}}{nome}")
    if el is None:
        raise _Estrutura(f"elemento {nome} ausente na assinatura")
    return el


def _achado(sev: Severidade, msg: str, codigo: str | None, sig: etree._Element | None) -> Achado:
    return Achado(sev, Camada.ASSINATURA, msg, FONTE, codigo_rejeicao=codigo,
                  xpath=None, linha=sig.sourceline if sig is not None else None,
                  regra_id="ASS-XMLDSIG")


def verificar_signature(sig: etree._Element, alvo: etree._Element, id_esperado: str,
                        fonte: str = FONTE, codigo297: str | None = "297",
                        codigo298: str | None = "298"
                        ) -> tuple[ResultadoAssinatura, list[Achado]]:
    """Verifica `sig` sobre `alvo` (elemento cujo Id deve ser `id_esperado`)."""
    res = ResultadoAssinatura(presente=True)

    def ach(msg: str, codigo: str | None) -> Achado:
        a = _achado(Severidade.ERRO, msg, codigo, sig)
        return Achado(a.severidade, a.camada, a.mensagem, fonte, codigo, None, a.xpath,
                      a.linha, a.regra_id)

    try:
        si = _filho(sig, "SignedInfo")
        if _filho(si, "CanonicalizationMethod").get("Algorithm") != C14N:
            raise _Estrutura("algoritmo de canonicalização fora do padrão (esperado C14N 1.0)")
        alg_sig = _filho(si, "SignatureMethod").get("Algorithm")
        if alg_sig not in _SIGNATURE_ALGS:
            raise _Estrutura(f"algoritmo de assinatura não aceito: {alg_sig}")
        refs = si.findall(f"{{{DSIG}}}Reference")
        if len(refs) != 1:
            raise _Estrutura(f"esperada 1 Reference, encontradas {len(refs)}")
        ref = refs[0]
        if ref.get("URI") != "#" + id_esperado:
            raise _Estrutura(f"Reference aponta para {ref.get('URI')!r}, esperado '#{id_esperado}'")
        raiz = sig.getroottree().getroot()
        if len(raiz.xpath("//*[@Id=$i]", i=id_esperado)) != 1:
            raise _Estrutura(f"Id {id_esperado} aparece mais de uma vez no documento")
        for t in ref.findall(f"{{{DSIG}}}Transforms/{{{DSIG}}}Transform"):
            if t.get("Algorithm") not in (ENVELOPED, C14N):
                raise _Estrutura(f"transform não aceito: {t.get('Algorithm')}")
        alg_dig = _filho(ref, "DigestMethod").get("Algorithm")
        if alg_dig not in _DIGEST_ALGS:
            raise _Estrutura(f"algoritmo de digest não aceito: {alg_dig}")
        digest_txt = (_filho(ref, "DigestValue").text or "").strip()
        informado = _b64(digest_txt, "DigestValue")
        sv_txt = _filho(sig, "SignatureValue").text
        cert_el = sig.find(f"{{{DSIG}}}KeyInfo/{{{DSIG}}}X509Data/{{{DSIG}}}X509Certificate")
        if cert_el is None:
            raise _Estrutura("KeyInfo/X509Data/X509Certificate ausente")
        try:
            cert = x509.load_der_x509_certificate(_b64(cert_el.text, "X509Certificate"))
        except ValueError as e:
            raise _Estrutura("X509Certificate ilegível") from e
        try:
            chave = cert.public_key()
        except (ValueError, UnsupportedAlgorithm) as e:
            raise _Estrutura("tipo de chave do certificado não suportado") from e
        if not isinstance(chave, rsa.RSAPublicKey):
            raise _Estrutura("certificado sem chave RSA")
    except _Estrutura as e:
        return res, [ach(f"Estrutura da assinatura fora do padrão: {e}", codigo298)]

    res.certificado = cert
    h = _DIGEST_ALGS[alg_dig]()
    dig = hashes.Hash(h)
    dig.update(canonico(alvo))
    calculado = dig.finalize()
    res.digest_informado = base64.b64encode(informado).decode()
    res.digest_calculado = base64.b64encode(calculado).decode()
    achados: list[Achado] = []
    if informado != calculado:
        achados.append(ach(
            "Assinatura difere do calculado: o XML foi alterado depois de assinado "
            f"(digest informado {res.digest_informado}, calculado {res.digest_calculado})",
            codigo297))
    try:
        valor = _b64(sv_txt, "SignatureValue")
        chave.verify(valor, canonico(si), padding.PKCS1v15(), _SIGNATURE_ALGS[alg_sig]())
    except (_Estrutura, InvalidSignature, UnsupportedAlgorithm, ValueError):
        achados.append(ach("SignatureValue não confere com o conteúdo assinado "
                           "(assinatura inválida ou corrompida)", codigo297))
    res.integra = not achados
    return res, achados


def verificar_assinatura(info: InfoDocumento) -> tuple[ResultadoAssinatura, list[Achado]]:
    doc, raiz = info.elemento_doc, info.raiz
    diretas = doc.findall(f"{{{DSIG}}}Signature")
    soltas = [] if raiz is doc else raiz.findall(f"{{{DSIG}}}Signature")
    internas = [s for s in doc.iter(f"{{{DSIG}}}Signature") if s.getparent() is not doc]
    if not (diretas or soltas or internas):
        return ResultadoAssinatura(), [Achado(
            Severidade.INFO, Camada.ASSINATURA, "Documento não assinado", FONTE)]

    def erro298(msg: str, sig) -> tuple[ResultadoAssinatura, list[Achado]]:
        return ResultadoAssinatura(presente=True), [_achado(Severidade.ERRO, msg, "298", sig)]

    if soltas:
        return erro298("Assinatura fora do elemento NFe/CTe (posição inválida)", soltas[0])
    if internas:
        return erro298("Assinatura dentro do elemento assinado (posição inválida)", internas[0])
    if len(diretas) != 1:
        return erro298(f"Documento com {len(diretas)} assinaturas (esperada 1)", diretas[-1])
    res, achados = verificar_signature(diretas[0], info.elemento_inf,
                                       info.elemento_inf.get("Id") or "")
    if not res.integra and info.tipo in (TipoDocumento.NFE_PROC, TipoDocumento.CTE_PROC):
        # A nota foi assinada isolada e depois embrulhada: namespaces extras declarados no
        # envelope (ex.: xmlns:xsi) entram no C14N inclusivo e quebram a conferência, mas o
        # conteúdo está intacto. Reconfere com a NFe/CTe como documento solto.
        solto = etree.fromstring(etree.tostring(info.elemento_doc))
        etree.cleanup_namespaces(solto)  # descarta declarações herdadas e não usadas
        sig2 = solto.find(f"{{{DSIG}}}Signature")
        inf2 = solto.find(info.elemento_inf.tag)
        if sig2 is not None and inf2 is not None:
            res2, _ = verificar_signature(sig2, inf2, info.elemento_inf.get("Id") or "")
            if res2.integra:
                return res2, [_achado(
                    Severidade.AVISO,
                    "Assinatura confere com a nota isolada, mas há namespaces extras no "
                    "envelope (nfeProc/cteProc); conteúdo íntegro", None, diretas[0])]
    return res, achados
