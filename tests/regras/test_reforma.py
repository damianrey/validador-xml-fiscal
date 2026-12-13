from decimal import Decimal as D

from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

RTC = "NFE-RTC"


def _item(vbc="100.00", p_uf="0.10", v_uf="0.10", p_mun="0.00", v_mun="0.00", p_cbs="0.90", v_cbs="0.90",
          v_ibs=None, extra_uf="", extra_cbs="", extra_g="", vbc_tag=True):
    v_ibs = v_ibs or f"{D(v_uf) + D(v_mun):.2f}"
    return (f"<IBSCBS><CST>000</CST><cClassTrib>000001</cClassTrib><gIBSCBS>"
            f"{f'<vBC>{vbc}</vBC>' if vbc_tag else ''}{extra_g}"
            f"<gIBSUF><pIBSUF>{p_uf}</pIBSUF>{extra_uf}<vIBSUF>{v_uf}</vIBSUF></gIBSUF>"
            f"<gIBSMun><pIBSMun>{p_mun}</pIBSMun><vIBSMun>{v_mun}</vIBSMun></gIBSMun><vIBS>{v_ibs}</vIBS>"
            f"<gCBS><pCBS>{p_cbs}</pCBS>{extra_cbs}<vCBS>{v_cbs}</vCBS></gCBS></gIBSCBS></IBSCBS>")


def _tot(vbc="100.00", dif_uf=None, v_uf="0.10", v_mun="0.00", v_ibs="0.10", v_cbs="0.90"):
    return ("<IBSCBSTot>" f"<vBCIBSCBS>{vbc}</vBCIBSCBS><gIBS><gIBSUF><vIBSUF>{v_uf}</vIBSUF></gIBSUF>"
            f"<gIBSMun><vIBSMun>{v_mun}</vIBSMun></gIBSMun><vIBS>{v_ibs}</vIBS></gIBS>"
            f"<gCBS><vCBS>{v_cbs}</vCBS></gCBS></IBSCBSTot>")


def _nota(item=None, tot=None, **kw):
    x = montar_nfe(**kw)
    x = com(x, ("<imposto/>", f"<imposto>{item if item is not None else _item()}</imposto>"))
    return com(x, ("</ICMSTot>", "</ICMSTot>" + (tot if tot is not None else _tot())))


def test_padrao_sem_achados():
    assert rodar(_nota(), RTC) == []


def test_valor_ibs_uf_1041():
    ach = rodar(_nota(_item(v_uf="0.50", v_ibs="0.50"), _tot(v_uf="0.50", v_ibs="0.50")), RTC)
    assert codigos(ach) == ["1041"] and "[nItem: 1]" in ach[0].mensagem
    # esperado 0,10; informado 0,11 está dentro da tolerância de 0,01
    assert rodar(_nota(_item(v_uf="0.11", v_ibs="0.11"), _tot(v_uf="0.11", v_ibs="0.11")), RTC) == []


def test_valor_ibs_municipio_1052_e_cbs_1069():
    assert codigos(rodar(_nota(_item(p_mun="1.00", v_mun="0.20", v_ibs="0.30"),
                               _tot(v_mun="0.20", v_ibs="0.30")), RTC)) == ["1052"]
    assert codigos(rodar(_nota(_item(v_cbs="0.50"), _tot(v_cbs="0.50")), RTC)) == ["1069"]


def test_reducao_de_base_e_aliquota_efetiva_no_calculo():
    # vRedBCCBS reduz a base da CBS: (100 - 50) * 0,9% = 0,45
    ok = _item(extra_g="<gRedBC><vRedBCCBS>50.00</vRedBCCBS></gRedBC>", v_cbs="0.45")
    # (1308 é de outra regra: gRedBC sem bem móvel usado; aqui só o cálculo importa)
    assert [a for a in rodar(_nota(ok, _tot(v_cbs="0.45")), RTC) if a.regra_id != "NFE-RTC-REDUCAO-BC"] == []
    # com gRed usa pAliqEfet: 0,9 * (1 - 0,4) = 0,54 -> vCBS 0,54
    red = ("<gRed><pRedAliq>40.00</pRedAliq><pAliqEfet>0.5400</pAliqEfet></gRed>")
    assert rodar(_nota(_item(extra_cbs=red, v_cbs="0.54"), _tot(v_cbs="0.54")), RTC) == []


def test_aliquota_efetiva_1064():
    red = "<gRed><pRedAliq>40.00</pRedAliq><pAliqEfet>0.6000</pAliqEfet></gRed>"
    ach = rodar(_nota(_item(extra_cbs=red, v_cbs="0.60"), _tot(v_cbs="0.60")), RTC)
    assert codigos(ach) == ["1064"]


def test_diferimento_1031():
    bom = "<gDif><pDif>50.00</pDif><vDif>0.05</vDif></gDif>"
    assert rodar(_nota(_item(extra_uf=bom, v_uf="0.05", v_ibs="0.05"), _tot(v_uf="0.05", v_ibs="0.05")), RTC) == []
    ruim = "<gDif><pDif>50.00</pDif><vDif>0.09</vDif></gDif>"
    ach = rodar(_nota(_item(extra_uf=ruim, v_uf="0.01", v_ibs="0.01"), _tot(v_uf="0.01", v_ibs="0.01")), RTC)
    assert codigos(ach)[0] == "1031"


def test_totais_1076_1080_1085_1091():
    ach = rodar(_nota(tot=_tot(vbc="99.00", v_uf="0.20", v_ibs="0.20", v_cbs="1.00")), RTC)
    assert codigos(ach) == ["1076", "1080", "1085", "1091"]


def test_total_ausente_1119_e_indevido_1118():
    assert codigos(rodar(_nota(tot=""), RTC)) == ["1119"]
    assert codigos(rodar(_nota(item="", tot=_tot()), RTC)) == ["1118"]


def test_grupo_ibscbs_ausente_1115_so_a_partir_de_2027():
    sem = montar_nfe(dh_emi="2027-02-10T10:00:00-03:00")
    assert codigos(rodar(sem, RTC)) == ["1115"]
    assert rodar(montar_nfe(), RTC) == []  # nota de 2026 não é cobrada
    dev = com(sem, ("<finNFe>1</finNFe>", "<finNFe>4</finNFe>"))
    assert rodar(dev, RTC) == []  # devolução tem exceção
    anp = com(sem, ("<indTot>1</indTot>", "<indTot>1</indTot>"), ("</prod>", "<comb><cProdANP>210203001</cProdANP></comb></prod>"))
    assert rodar(anp, RTC) == []  # combustível: exceção por tabela não embutida
