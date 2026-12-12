"""Detecção do tipo de documento fiscal (NF-e / CT-e)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from lxml import etree

from .achado import Achado, Camada, Severidade

NS_NFE = "http://www.portalfiscal.inf.br/nfe"
NS_CTE = "http://www.portalfiscal.inf.br/cte"
FONTE = "Detecção do documento"


class TipoDocumento(StrEnum):
    NFE = "NFE"
    NFE_PROC = "NFE_PROC"
    ENVI_NFE = "ENVI_NFE"
    CTE = "CTE"
    CTE_PROC = "CTE_PROC"


# nome local da raiz -> (tipo, documento, namespace, nome do elemento do documento)
_RAIZES = {
    "NFe": (TipoDocumento.NFE, "nfe", NS_NFE),
    "nfeProc": (TipoDocumento.NFE_PROC, "nfe", NS_NFE),
    "enviNFe": (TipoDocumento.ENVI_NFE, "nfe", NS_NFE),
    "CTe": (TipoDocumento.CTE, "cte", NS_CTE),
    "cteProc": (TipoDocumento.CTE_PROC, "cte", NS_CTE),
}


@dataclass
class InfoDocumento:
    tipo: TipoDocumento
    documento: str
    modelo: int
    versao_layout: str
    dh_emi: datetime | None
    chave: str | None
    raiz: etree._Element
    elemento_doc: etree._Element
    elemento_inf: etree._Element
    mensagem_xsd: str


def _erro(msg: str) -> Achado:
    return Achado(Severidade.ERRO, Camada.DETECCAO, msg, FONTE)


def detectar(arvore: etree._ElementTree) -> tuple[InfoDocumento | None, list[Achado]]:
    raiz = arvore.getroot()
    q = etree.QName(raiz)
    if q.localname not in _RAIZES:
        return None, [_erro(f"Tipo de documento não suportado: {q.localname}")]
    tipo, documento, ns = _RAIZES[q.localname]
    if q.namespace != ns:
        return None, [_erro(f"Namespace ausente ou inválido: esperado {ns}")]

    nome_doc = "NFe" if documento == "nfe" else "CTe"
    nome_inf = "infNFe" if documento == "nfe" else "infCte"
    if q.localname == nome_doc:
        el_doc = raiz
    else:
        docs = raiz.findall(f"{{{ns}}}{nome_doc}")
        if len(docs) > 1:
            return None, [_erro(f"Lote com {len(docs)} notas: valide cada nota separadamente")]
        if not docs:
            return None, [_erro(f"Elemento {nome_doc} ausente em {q.localname}")]
        el_doc = docs[0]

    el_inf = el_doc.find(f"{{{ns}}}{nome_inf}")
    if el_inf is None:
        return None, [_erro(f"Elemento {nome_inf} ausente")]

    achados: list[Achado] = []
    ide = el_inf.find(f"{{{ns}}}ide")
    mod_el = ide.find(f"{{{ns}}}mod") if ide is not None else None
    if mod_el is None or not (mod_el.text or "").strip().isdigit():
        return None, [_erro("Campo ide/mod (modelo do documento) ausente ou inválido")]
    modelo = int(mod_el.text.strip())

    dh_emi = None
    dh_el = ide.find(f"{{{ns}}}dhEmi")
    if dh_el is not None and dh_el.text:
        try:
            dh_emi = datetime.fromisoformat(dh_el.text.strip())
            if dh_emi.tzinfo is None:
                achados.append(Achado(Severidade.AVISO, Camada.DETECCAO,
                                      "dhEmi sem fuso horário", FONTE))
        except ValueError:
            achados.append(Achado(Severidade.AVISO, Camada.DETECCAO,
                                  f"dhEmi inválido: {dh_el.text}", FONTE))

    id_attr = el_inf.get("Id") or ""
    chave = id_attr[3:] if id_attr[:3] in ("NFe", "CTe") else (id_attr or None)

    return InfoDocumento(
        tipo=tipo, documento=documento, modelo=modelo,
        versao_layout=el_inf.get("versao") or "", dh_emi=dh_emi, chave=chave,
        raiz=raiz, elemento_doc=el_doc, elemento_inf=el_inf,
        mensagem_xsd=q.localname,
    ), achados
