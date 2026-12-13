from tests.fabrica import montar_nfe
from tests.regras.util import codigos, com, rodar

M, MT = "NFE-RTC-MONOFASICO", "NFE-RTC-MONOFASICO-TOTAIS"
D27, D29 = "2027-02-10T10:00:00-03:00", "2029-02-10T10:00:00-03:00"


def _nfe(classe: str, mono: str, dh: str = D27, total: str = "") -> bytes:
    x = montar_nfe(dh_emi=dh)
    x = com(x, ("<imposto/>", f"<imposto><IBSCBS><CST>620</CST><cClassTrib>{classe}</cClassTrib><gIBSCBSMono>{mono}</gIBSCBSMono></IBSCBS></imposto>"))
    return com(x, ("</total>", f"<IBSCBSTot>{total}</IBSCBSTot></total>")) if total else x


IBS_AV = ("<gIBSMonoAdValorem><gMonoPadrao><vBCMono>100.00</vBCMono><pAliqMonoUF>5</pAliqMonoUF><vIBSMonoUF>5.00</vIBSMonoUF>"
          "<pAliqMonoMun>2</pAliqMonoMun><vIBSMonoMun>2.00</vIBSMonoMun><vIBSMono>7.00</vIBSMono></gMonoPadrao></gIBSMonoAdValorem>")
CBS_AR = ("<gCBSMonoAdRem><gMonoPadrao><qBCMono>10.0000</qBCMono><adRemCBS>0.5000</adRemCBS><vCBSMono>5.00</vCBSMono></gMonoPadrao></gCBSMonoAdRem>")


def test_regime_de_2027_ibs_ad_valorem_e_cbs_ad_rem_sem_achados():
    assert rodar(_nfe("620001", IBS_AV + CBS_AR), M) == []


def test_regime_errado_para_o_ano_1219_1245_1228_1258():
    ibs_ar = "<gIBSMonoAdRem><gMonoPadrao><qBCMono>1</qBCMono><adRemIBS>1</adRemIBS><vIBSMono>1.00</vIBSMono></gMonoPadrao></gIBSMonoAdRem>"
    assert codigos(rodar(_nfe("620001", ibs_ar + CBS_AR), M)) == ["1219", "1229"]  # ad rem indevido; ad valorem faltando
    cbs_av = "<gCBSMonoAdValorem><gMonoPadrao><vBCMono>100</vBCMono><pAliqMonoCBS>1</pAliqMonoCBS><vCBSMono>1.00</vCBSMono></gMonoPadrao></gCBSMonoAdValorem>"
    assert codigos(rodar(_nfe("620001", IBS_AV + cbs_av), M)) == ["1246", "1258"]
    # 2029: IBS passa a ser ad rem; ad valorem do IBS é indevido
    assert "1228" in codigos(rodar(_nfe("620001", IBS_AV + CBS_AR, D29), M))


def test_regime_exigido_quando_ausente_1220_1229_1246():
    assert codigos(rodar(_nfe("620001", CBS_AR), M)) == ["1229"]
    assert codigos(rodar(_nfe("620001", IBS_AV), M)) == ["1246"]


def test_subgrupos_conforme_indicadores_1125_1126_1127_1128_1108_1109():
    # 620002: padrão e retenção exigidos; sem eles -> 1230 e 1235 (IBS ad valorem) e 1247 e 1250 (CBS ad rem)
    vazio = "<gIBSMonoAdValorem/><gCBSMonoAdRem/>"
    assert codigos(rodar(_nfe("620002", vazio), M)) == ["1230", "1235", "1247", "1250"]
    # 620001 não permite retenção nem retido anteriormente
    extra = IBS_AV.replace("</gIBSMonoAdValorem>", "<gMonoReten/><gMonoRet/></gIBSMonoAdValorem>") + CBS_AR
    assert codigos(rodar(_nfe("620001", extra), M)) == ["1236", "1239"]


def test_valores_calculados_1232_1233_1234_1249():
    ruim = IBS_AV.replace("<vIBSMonoUF>5.00", "<vIBSMonoUF>9.00").replace("<vIBSMonoMun>2.00", "<vIBSMonoMun>9.00")
    assert codigos(rodar(_nfe("620001", ruim + CBS_AR), M)) == ["1232", "1233", "1234"]
    assert codigos(rodar(_nfe("620001", IBS_AV + CBS_AR.replace("<vCBSMono>5.00", "<vCBSMono>9.00")), M)) == ["1249"]
    soma = IBS_AV.replace("<vIBSMono>7.00", "<vIBSMono>8.00")
    assert codigos(rodar(_nfe("620001", soma + CBS_AR), M)) == ["1234"]


def test_total_do_item_e_totais_da_nota():
    mono = IBS_AV + CBS_AR + "<vTotIBSMonoItem>7.00</vTotIBSMonoItem><vTotCBSMonoItem>5.00</vTotCBSMonoItem>"
    tot_ok = "<gMono><vIBSMono>7.00</vIBSMono><vCBSMono>5.00</vCBSMono></gMono>"
    assert rodar(_nfe("620001", mono, total=tot_ok), MT) == []
    assert codigos(rodar(_nfe("620001", mono.replace("<vTotIBSMonoItem>7.00", "<vTotIBSMonoItem>1.00"), total=tot_ok), MT)) == ["1070"]
    assert codigos(rodar(_nfe("620001", mono, total=tot_ok.replace("<vIBSMono>7.00", "<vIBSMono>1.00")), MT)) == ["1092"]
    assert codigos(rodar(_nfe("620001", mono, total=tot_ok.replace("<vCBSMono>5.00", "<vCBSMono>1.00")), MT)) == ["1093"]
