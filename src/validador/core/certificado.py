"""Certificado do emitente: titular, validade (na emissão) e cadeia ICP-Brasil (AVISO)."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.x509.oid import NameOID, ObjectIdentifier
from lxml import etree

from ..base.cadeia_icp import CadeiaICP
from .achado import Achado, Camada, Severidade
from .deteccao import InfoDocumento

FONTE = "ICP-Brasil / MOC 7.0 – certificado do emitente"
OID_CNPJ = ObjectIdentifier("2.16.76.1.3.3")
_SEM_FUSO = timezone(timedelta(hours=-3))
_CNPJ = re.compile(rb"[0-9A-Z]{14}")


def cnpj_do_certificado(cert: x509.Certificate) -> str | None:
    try:
        san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
        for nome in san:
            if isinstance(nome, x509.OtherName) and nome.type_id == OID_CNPJ:
                m = _CNPJ.search(nome.value)
                if m:
                    return m.group().decode()
    except (x509.ExtensionNotFound, x509.DuplicateExtension, ValueError):
        pass
    cn = _cn(cert)
    m = re.search(r":([0-9A-Z]{14})$", cn)
    return m.group(1) if m else None


def _cn(cert: x509.Certificate) -> str:
    attrs = cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)
    return str(attrs[0].value) if attrs else ""


def titular_do_certificado(cert: x509.Certificate) -> str:
    return re.sub(r":[0-9A-Z]{14}$", "", _cn(cert))


def _aviso(msg: str) -> Achado:
    return Achado(Severidade.AVISO, Camada.ASSINATURA, msg, FONTE, regra_id="ASS-CERT")


def _cnpj_emitente(info: InfoDocumento) -> str | None:
    ns = etree.QName(info.elemento_inf).namespace
    el = info.elemento_inf.find(f"{{{ns}}}emit/{{{ns}}}CNPJ")
    return (el.text or "").strip() or None if el is not None else None


def achados_certificado(cert: x509.Certificate, info: InfoDocumento,
                        cadeia: CadeiaICP) -> list[Achado]:
    achados: list[Achado] = []
    emissao = info.dh_emi
    if emissao is not None:
        if emissao.tzinfo is None:
            emissao = emissao.replace(tzinfo=_SEM_FUSO)
        ini, fim = cert.not_valid_before_utc, cert.not_valid_after_utc
        if not ini <= emissao <= fim:
            achados.append(_aviso(
                "Certificado fora da validade na data de emissão "
                f"(válido de {ini:%d/%m/%Y} a {fim:%d/%m/%Y})"))
    emit = _cnpj_emitente(info)
    if emit is not None:
        cnpj = cnpj_do_certificado(cert)
        if cnpj is None:
            achados.append(_aviso(
                "Não foi possível identificar o CNPJ no certificado (e-CPF?)"))
        elif cnpj[:8] != emit[:8]:
            achados.append(_aviso(
                f"Certificado pertence a outro titular (CNPJ do certificado {cnpj}, "
                f"emitente {emit})"))
    if cadeia.sem_raizes:
        achados.append(_aviso(
            "Base sem certificados da ICP-Brasil: cadeia não verificada"))
    elif emissao is not None:
        razao = cadeia.verificar(cert, emissao)
        if razao is not None:
            achados.append(_aviso(
                f"Cadeia de certificação não validada pela ICP-Brasil: {razao}"))
    return achados
