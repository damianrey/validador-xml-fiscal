import zipfile
from datetime import date
from pathlib import Path

import pytest

from validador.base import importador
from validador.base.catalogo import EntradaCatalogo
from validador.base.importador import ErroImportacao, importar_pendentes, importar_zip

MINI = Path(__file__).resolve().parents[1] / "dados" / "mini_xsd"


def _zip(pasta: Path, nome: str, membros: dict[str, bytes] | None = None) -> Path:
    if membros is None:
        membros = {"nfe_v4.00.xsd": (MINI / "nfe_v4.00.xsd").read_bytes(),
                   "tiposBasico_v4.00.xsd": (MINI / "tiposBasico_v4.00.xsd").read_bytes()}
    z = pasta / nome
    with zipfile.ZipFile(z, "w") as zf:
        for k, v in membros.items():
            zf.writestr(k, v)
    return z


def _entrada(hashes=None):
    return EntradaCatalogo("PL_T", "nfe", "4.00", "NT teste", date(2026, 1, 1), None,
                           {"NFe": "nfe_v4.00.xsd"}, hashes or {})


def _nunca(_):
    raise AssertionError("não deveria perguntar")


def test_importa_com_catalogo_confirmada(tmp_path):
    z = _zip(tmp_path, "PL_T.zip")
    dest = tmp_path / "base"
    dest.mkdir()
    p = importar_zip(z, dest, [_entrada()], _nunca)
    assert p.confirmada and p.vigencia_inicio == date(2026, 1, 1) and p.origem == "importada"
    assert (dest / "PL_T" / "nfe_v4.00.xsd").exists() and (dest / "PL_T" / "pacote.json").exists()
    assert p.xsd_raiz == {"NFe": "nfe_v4.00.xsd"} and p.divergente is False


def test_importa_sem_catalogo_pergunta_e_marca_nao_confirmada(tmp_path):
    z = _zip(tmp_path, "PL_T.zip")
    dest = tmp_path / "base"
    dest.mkdir()
    p = importar_zip(z, dest, [], lambda pl: date(2026, 5, 1))
    assert not p.confirmada and p.vigencia_inicio == date(2026, 5, 1)
    assert p.xsd_raiz == {"NFe": "nfe_v4.00.xsd"} and p.documento == "nfe"


def test_cancelar_pergunta_nao_deixa_pasta(tmp_path):
    z = _zip(tmp_path, "PL_T.zip")
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="cancelada"):
        importar_zip(z, dest, [], lambda pl: None)
    assert list(dest.iterdir()) == []


def test_path_traversal_recusado(tmp_path):
    z = _zip(tmp_path, "PL_T.zip", {"../fora.xsd": b"<x/>", "nfe_v4.00.xsd": b"<x/>"})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="Caminho inválido"):
        importar_zip(z, dest, [_entrada()], _nunca)
    assert not (tmp_path / "fora.xsd").exists() and list(dest.iterdir()) == []


def test_exe_recusado(tmp_path):
    z = _zip(tmp_path, "PL_T.zip", {"nfe_v4.00.xsd": b"<x/>", "setup.exe": b"MZ"})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="não permitido"):
        importar_zip(z, dest, [_entrada()], _nunca)


def test_zip_sem_xsd_raiz(tmp_path):
    z = _zip(tmp_path, "PL_T.zip", {"leiame.txt": b"oi", "outro.xsd": b"<x/>"})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="não parece ser um pacote"):
        importar_zip(z, dest, [], lambda p: date(2026, 1, 1))


def test_zip_grande_recusado(tmp_path, monkeypatch):
    monkeypatch.setattr(importador, "LIMITE_DESCOMPACTADO", 10)
    z = _zip(tmp_path, "PL_T.zip")
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="tamanho máximo"):
        importar_zip(z, dest, [_entrada()], _nunca)


def test_xsd_quebrado_recusado(tmp_path):
    quebrado = (b'<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">'
                b'<xs:element name="a" type="naoexiste"/></xs:schema>')
    z = _zip(tmp_path, "PL_T.zip", {"nfe_v4.00.xsd": quebrado})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="Schema inválido"):
        importar_zip(z, dest, [_entrada()], _nunca)
    assert list(dest.iterdir()) == []


def test_referencia_externa_recusada(tmp_path):
    ext = (b'<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">'
           b'<xs:include schemaLocation="http://exemplo.invalid/x.xsd"/></xs:schema>')
    z = _zip(tmp_path, "PL_T.zip", {"nfe_v4.00.xsd": ext})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="endereço externo"):
        importar_zip(z, dest, [_entrada()], _nunca)


def test_hash_divergente_marca_e_hash_ok_nao(tmp_path):
    import hashlib
    z = _zip(tmp_path, "PL_T.zip")
    dest = tmp_path / "base"
    dest.mkdir()
    p = importar_zip(z, dest, [_entrada({"nfe_v4.00.xsd": "0" * 64})], _nunca)
    assert p.divergente is True
    real = hashlib.sha256((MINI / "nfe_v4.00.xsd").read_bytes()).hexdigest()
    dest2 = tmp_path / "base2"
    dest2.mkdir()
    p2 = importar_zip(z, dest2, [_entrada({"nfe_v4.00.xsd": real})], _nunca)
    assert p2.divergente is False


def test_importar_pendentes_pula_ja_importado(tmp_path):
    pacotes = tmp_path / "pacotes"
    pacotes.mkdir()
    _zip(pacotes, "PL_T.zip")
    _zip(pacotes, "PL_RUIM.zip", {"leiame.txt": b"x"})
    dest = tmp_path / "base"
    dest.mkdir()
    r1 = importar_pendentes(pacotes, dest, [_entrada()], lambda p: date(2026, 1, 1))
    assert len(r1) == 2
    por_nome = {c.name: v for c, v in r1}
    assert por_nome["PL_T.zip"].pl_id == "PL_T" and isinstance(por_nome["PL_RUIM.zip"], ErroImportacao)
    r2 = importar_pendentes(pacotes, dest, [_entrada()], lambda p: date(2026, 1, 1))
    assert [c.name for c, _ in r2] == ["PL_RUIM.zip"]


def test_nomes_duplicados_com_conteudo_diferente_recusados(tmp_path):
    base = (MINI / "nfe_v4.00.xsd").read_bytes()
    z = _zip(tmp_path, "PL_T.zip", {"A/nfe_v4.00.xsd": base, "B/tiposBasico_v4.00.xsd": b"<a/>",
                                    "A/tiposBasico_v4.00.xsd": b"<b/>"})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="Arquivo duplicado no pacote"):
        importar_zip(z, dest, [_entrada()], _nunca)
    assert list(dest.iterdir()) == []


def test_nomes_duplicados_identicos_aceitos(tmp_path):
    tipos = (MINI / "tiposBasico_v4.00.xsd").read_bytes()
    z = _zip(tmp_path, "PL_T.zip", {"A/nfe_v4.00.xsd": (MINI / "nfe_v4.00.xsd").read_bytes(),
                                    "A/tiposBasico_v4.00.xsd": tipos, "B/tiposBasico_v4.00.xsd": tipos})
    dest = tmp_path / "base"
    dest.mkdir()
    assert importar_zip(z, dest, [_entrada()], _nunca).pl_id == "PL_T"


def test_entrada_de_catalogo_nao_confirmada_propaga(tmp_path):
    z = _zip(tmp_path, "PL_T.zip")
    dest = tmp_path / "base"
    dest.mkdir()
    e = EntradaCatalogo("PL_T", "nfe", "4.00", "NT", date(2026, 1, 1), None,
                        {"NFe": "nfe_v4.00.xsd"}, {}, confirmada=False)
    p = importar_zip(z, dest, [e], _nunca)
    assert p.confirmada is False and p.vigencia_inicio == date(2026, 1, 1)


def test_zip_corrompido_vira_erro_importacao(tmp_path):
    z = _zip(tmp_path, "PL_T.zip")
    dados = bytearray(z.read_bytes())
    i = dados.find(b"<xs:schema")
    dados[i + 5] ^= 0xFF  # CRC deixa de bater
    z.write_bytes(bytes(dados))
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="corrompido ou protegido"):
        importar_zip(z, dest, [_entrada()], _nunca)
    assert list(dest.iterdir()) == []
    pend = importar_pendentes(tmp_path, dest, [_entrada()], _nunca)
    assert isinstance(pend[0][1], ErroImportacao)  # não derruba a execução


@pytest.mark.parametrize("local", ["&#104;ttp://exemplo.invalid/x.xsd", "../fora.xsd", r"\\servidor\share\x.xsd",
                                   "file:///C:/x.xsd", "inexistente.xsd"])
def test_schema_location_so_aceita_arquivo_do_proprio_pacote(tmp_path, local):
    xsd = (b'<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">'
           b'<xs:import namespace="urn:y" schemaLocation="' + local.encode() + b'"/></xs:schema>')
    z = _zip(tmp_path, "PL_T.zip", {"nfe_v4.00.xsd": xsd})
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao, match="fora do pacote"):
        importar_zip(z, dest, [_entrada()], _nunca)


def test_deflate_corrompido_nao_derruba_importacao(tmp_path):
    z = tmp_path / "PL_T.zip"
    with zipfile.ZipFile(z, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("nfe_v4.00.xsd", (MINI / "nfe_v4.00.xsd").read_bytes() * 20)
    with zipfile.ZipFile(z) as zf:
        info = zf.infolist()[0]
    dados = bytearray(z.read_bytes())
    ini = info.header_offset + 30 + len(info.filename)
    for i in range(ini + 2, ini + 40):
        dados[i] = 0xFF  # stream deflate inválido (zlib.error, não BadZipFile/OSError)
    z.write_bytes(bytes(dados))
    dest = tmp_path / "base"
    dest.mkdir()
    with pytest.raises(ErroImportacao):
        importar_zip(z, dest, [_entrada()], _nunca)
    pend = importar_pendentes(tmp_path, dest, [_entrada()], _nunca)
    assert isinstance(pend[0][1], ErroImportacao)
