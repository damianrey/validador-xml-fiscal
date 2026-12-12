"""Fábrica de XMLs sintéticos para testes (nenhum dado real)."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from lxml import etree

from validador.core.digitos import dv_chave

NS = "http://www.portalfiscal.inf.br/nfe"
_UF_CUF = {"SP": "35", "RJ": "33", "RS": "43", "MG": "31"}


def montar_chave(*, cuf="35", cnpj="11222333000181", modelo="55", serie="1", nnf="123",
                 tp_emis="1", cnf="12345678", dh_emi="2026-11-10T10:00:00-03:00") -> str:
    d = datetime.fromisoformat(dh_emi)
    base = (f"{cuf}{d:%y%m}{cnpj}{modelo.zfill(2)}{serie.zfill(3)}"
            f"{nnf.zfill(9)}{tp_emis}{cnf.zfill(8)}")
    assert len(base) == 43, base
    return base + str(dv_chave(base))


def _d(v: Decimal) -> str:
    return format(v, "f")


def montar_nfe(*, cuf="35", cnpj="11222333000181", modelo="55", serie="1", nnf="123",
               tp_emis="1", cnf="12345678", dh_emi="2026-11-10T10:00:00-03:00", tp_nf="1",
               uf_emit="SP", cmun_emit="3550308",
               itens=((Decimal("2"), Decimal("10.00"), Decimal("20.00"), "5102"),),
               v_prod=None, v_nf=None, chave=None, proc=False, envi=False,
               versao="4.00", assinar=None, algoritmo_assinatura="sha1",
               digval=None) -> bytes:
    if chave is None:
        chave = montar_chave(cuf=cuf, cnpj=cnpj, modelo=modelo, serie=serie, nnf=nnf,
                             tp_emis=tp_emis, cnf=cnf, dh_emi=dh_emi)
    soma = sum((i[2] for i in itens if (i[4] if len(i) > 4 else 1) == 1), Decimal("0"))
    v_prod = soma if v_prod is None else v_prod
    v_nf = v_prod if v_nf is None else v_nf
    dets = ""
    for n, it in enumerate(itens, 1):
        q, vun, vp, cfop = it[:4]
        ind = it[4] if len(it) > 4 else 1
        dets += (
            f'<det nItem="{n}"><prod><cProd>P{n}</cProd><cEAN>SEM GTIN</cEAN>'
            f"<xProd>Produto {n}</xProd><NCM>84713012</NCM><CFOP>{cfop}</CFOP>"
            f"<uCom>UN</uCom><qCom>{_d(q)}</qCom><vUnCom>{_d(vun)}</vUnCom>"
            f"<vProd>{_d(vp)}</vProd><indTot>{ind}</indTot></prod><imposto/></det>"
        )
    zeros = "".join(f"<{t}>0.00</{t}>" for t in (
        "vBC", "vICMS", "vICMSDeson", "vFCP", "vBCST", "vST", "vFCPST", "vFCPSTRet"))
    zeros2 = "".join(f"<{t}>0.00</{t}>" for t in (
        "vFrete", "vSeg", "vDesc", "vII", "vIPI", "vIPIDevol", "vPIS", "vCOFINS", "vOutro"))
    nfe = (
        f'<NFe xmlns="{NS}"><infNFe versao="{versao}" Id="NFe{chave}">'
        f"<ide><cUF>{cuf}</cUF><cNF>{cnf}</cNF><natOp>Venda</natOp><mod>{modelo}</mod>"
        f"<serie>{serie}</serie><nNF>{nnf}</nNF><dhEmi>{dh_emi}</dhEmi><tpNF>{tp_nf}</tpNF>"
        f"<idDest>1</idDest><cMunFG>{cmun_emit}</cMunFG><tpImp>1</tpImp><tpEmis>{tp_emis}</tpEmis>"
        f"<cDV>{chave[-1]}</cDV><tpAmb>2</tpAmb><finNFe>1</finNFe><indFinal>1</indFinal>"
        f"<indPres>1</indPres><procEmi>0</procEmi><verProc>teste</verProc></ide>"
        f"<emit><CNPJ>{cnpj}</CNPJ><xNome>EMPRESA TESTE LTDA</xNome><enderEmit>"
        f"<xLgr>Rua A</xLgr><nro>1</nro><xBairro>Centro</xBairro><cMun>{cmun_emit}</cMun>"
        f"<xMun>Cidade</xMun><UF>{uf_emit}</UF><CEP>01001000</CEP></enderEmit>"
        f"<IE>111111111111</IE><CRT>3</CRT></emit>"
        f"{dets}"
        f"<total><ICMSTot>{zeros}<vProd>{_d(v_prod)}</vProd>{zeros2}"
        f"<vNF>{_d(v_nf)}</vNF></ICMSTot></total></infNFe></NFe>"
    )
    digest = digval or "AAAA"
    if assinar is not None:
        from tests.assinar import assinar_elemento
        raiz = etree.fromstring(nfe.encode("utf-8"))
        dg = assinar_elemento(raiz, assinar, algoritmo_assinatura)
        digest = digval or dg
        nfe = etree.tostring(raiz, encoding="unicode")
    if proc:
        nfe = (
            f'<nfeProc xmlns="{NS}" versao="{versao}">' + nfe.replace(f' xmlns="{NS}"', "", 1)
            + f'<protNFe versao="{versao}"><infProt><tpAmb>2</tpAmb><verAplic>T</verAplic>'
            f"<chNFe>{chave}</chNFe><dhRecbto>{dh_emi}</dhRecbto><nProt>135260000000001</nProt>"
            f"<digVal>{digest}</digVal><cStat>100</cStat><xMotivo>Autorizado o uso da NF-e</xMotivo>"
            f"</infProt></protNFe></nfeProc>"
        )
    elif envi:
        nfe = (
            f'<enviNFe xmlns="{NS}" versao="{versao}"><idLote>1</idLote><indSinc>1</indSinc>'
            + nfe.replace(f' xmlns="{NS}"', "", 1) + "</enviNFe>"
        )
    return ('<?xml version="1.0" encoding="UTF-8"?>' + nfe).encode("utf-8")


NS_CTE = "http://www.portalfiscal.inf.br/cte"


def montar_cte(*, chave: str | None = None, dh_emi: str = "2026-11-10T10:00:00-03:00",
               cnpj: str = "11222333000181", proc: bool = False, assinar=None,
               algoritmo_assinatura: str = "sha1", digval: str | None = None) -> bytes:
    """CT-e 4.00 mínimo: só o que a detecção exige (não valida contra o XSD)."""
    if chave is None:
        chave = montar_chave(cnpj=cnpj, modelo="57", dh_emi=dh_emi)
    cte = (
        f'<CTe xmlns="{NS_CTE}"><infCte versao="4.00" Id="CTe{chave}">'
        f"<ide><cUF>35</cUF><mod>57</mod><dhEmi>{dh_emi}</dhEmi></ide>"
        f"<emit><CNPJ>{cnpj}</CNPJ><xNome>EMPRESA TESTE LTDA</xNome></emit></infCte></CTe>"
    )
    digest = digval or "AAAA"
    if assinar is not None:
        from tests.assinar import assinar_elemento
        raiz = etree.fromstring(cte.encode("utf-8"))
        dg = assinar_elemento(raiz, assinar, algoritmo_assinatura)
        digest = digval or dg
        cte = etree.tostring(raiz, encoding="unicode")
    if proc:
        cte = (
            f'<cteProc xmlns="{NS_CTE}" versao="4.00">' + cte.replace(f' xmlns="{NS_CTE}"', "", 1)
            + f'<protCTe versao="4.00"><infProt><tpAmb>2</tpAmb><verAplic>T</verAplic>'
            f"<chCTe>{chave}</chCTe><dhRecbto>{dh_emi}</dhRecbto><nProt>135260000000001</nProt>"
            f"<digVal>{digest}</digVal><cStat>100</cStat><xMotivo>Autorizado o uso do CT-e</xMotivo>"
            f"</infProt></protCTe></cteProc>"
        )
    return ('<?xml version="1.0" encoding="UTF-8"?>' + cte).encode("utf-8")
