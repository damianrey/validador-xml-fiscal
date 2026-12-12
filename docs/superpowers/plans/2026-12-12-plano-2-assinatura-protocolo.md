# Validador XML Fiscal — Plano 2: Assinatura, Certificado e Protocolo (offline)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Verificar offline a assinatura digital do emitente, o certificado (validade, titular, cadeia ICP-Brasil) e o protocolo de autorização dos XMLs de NF-e/NFC-e/CT-e, integrado ao pipeline e à CLI (spec 7.4).

**Architecture:** Três módulos de núcleo independentes de interface — `core/assinatura.py` (XMLDSig sobre lxml + cryptography, sem signxml em runtime), `core/certificado.py` + `base/cadeia_icp.py` (titular, validade, cadeia), `core/protocolo.py` (coerência chave × protocolo × digest) — chamados em sequência por `validador._pipeline` depois das regras. Nenhum acesso à rede em runtime e nenhum certificado/chave privada real: o certificado A1 do usuário **não é usado** (spec seção 3, consulta online é fase 2).

**Tech Stack:** Python 3.12+, lxml, `cryptography>=42` (runtime); `signxml>=5` só como dependência de **teste** (assinador independente do verificador); pytest.

**Spec:** `docs/superpowers/specs/2026-12-12-validador-xml-fiscal-design.md` (seção 7.4; seção 4 anti-objetivos; seção 5 restrições). Plano anterior: `docs/superpowers/plans/2026-12-12-plano-1-nucleo-cli.md` (já implementado na `main`).

## Global Constraints

- Python 3.12+; runtime adiciona apenas `cryptography>=42`. `signxml` só em `[project.optional-dependencies] dev`.
- **Sem rede em runtime.** Sem consulta a CRL/OCSP (revogação não é verificada; dizer isso no README).
- Mensagens (`Achado.mensagem`) em **português**, legíveis por quem está no suporte.
- **Falso positivo de rejeição é anti-objetivo** (spec 4): só recebem `codigo_rejeicao` os achados abaixo, e todos com a fonte "MOC 7.0 – assinatura digital (código a confirmar no MOC)": **297** (digest ou SignatureValue não conferem) e **298** (estrutura/algoritmo/Reference fora do padrão). Demais achados de assinatura, certificado e protocolo **não têm código**.
- **Falha de cadeia ICP-Brasil = AVISO na v1** (spec 7.4); certificado vencido na emissão, titular divergente e cadeia ausente também são AVISO.
- Documento **sem assinatura** = INFO "Documento não assinado" (caso de pré-transmissão), nunca erro. XML assinado sem protocolo = AVISO.
- Algoritmos aceitos (NF-e/CT-e 4.00): canonicalização `http://www.w3.org/TR/2001/REC-xml-c14n-20010315`; transforms `http://www.w3.org/2000/09/xmldsig#enveloped-signature` e o c14n acima; assinatura `http://www.w3.org/2000/09/xmldsig#rsa-sha1` ou `http://www.w3.org/2001/04/xmldsig-more#rsa-sha256`; digest `http://www.w3.org/2000/09/xmldsig#sha1` ou `http://www.w3.org/2001/04/xmlenc#sha256`.
- Valores de data: validade do certificado é avaliada **na data de emissão (`dhEmi`)**, nunca na data de hoje; `dhEmi` sem fuso é tratado como `-03:00`.
- Nenhuma chave privada, `.pfx`, senha ou certificado de cliente no repositório. Chaves de teste são geradas em memória pelos testes.
- Commits sem linhas de co-autoria; antes de commitar, `git branch --show-current` e `git status`. Trabalho na `main` (decisão do usuário: sem branches).
- Rodar apenas os testes do arquivo modificado durante a tarefa; suíte completa (`.venv\Scripts\pytest -q`) só no fechamento da Task 5 e da Task 7.

## Review Focus

1. **XML alterado depois de assinado** (um espaço/atributo/valor mudado dentro de `infNFe`) → ERRO 297, sem exceção e sem dizer "assinatura válida". → teste na Task 2.
2. **Ataque de "signature wrapping" / Reference errada** (URI aponta para outro `Id`, duas assinaturas, `Signature` fora de `NFe`/`CTe`, dois `infNFe`) → ERRO 298, nunca "íntegra". → teste na Task 2.
3. **Variações de namespace/prefixo** (`<Signature xmlns="...dsig#">` padrão da SEFAZ × `<ds:Signature>`), assinatura em `nfeProc`, em `enviNFe` e em CT-e → mesmo resultado. → testes nas Tasks 2 e 4.
4. **Certificado vencido hoje mas válido na emissão (e o inverso)** e e-CPF/certificado sem CNPJ → decide pela data de emissão; sem CNPJ vira AVISO, sem exceção. → teste na Task 3.
5. **Base64/KeyInfo corrompidos** (`SignatureValue` ilegível, `X509Certificate` ausente ou lixo, `DigestValue` vazio) → ERRO/AVISO claro, nunca traceback. → teste na Task 2.
6. **XML autorizado trocado** (`nfeProc` cujo `protNFe` é de outra nota, ou `digVal` ≠ `DigestValue` da assinatura) → ERRO sem código ("XML alterado após a autorização"). → teste na Task 4.

---

## Estrutura de arquivos

```
src/validador/
  core/assinatura.py        # XMLDSig: localizar, verificar (297/298), extrair certificado
  core/certificado.py       # CNPJ/titular do certificado; achados de validade/titular/cadeia
  core/protocolo.py         # protNFe/protCTe × chave × digest
  base/cadeia_icp.py        # CadeiaICP: carregar ACs, verificar cadeia
  validador.py              # (modifica) Ambiente.cadeia + chamadas no pipeline
base_embutida/certificados/icp-brasil/*.crt     # Task 6
tools/atualizar_certificados.py                 # Task 6
tests/
  pki.py                    # gera AC raiz/intermediária/folha em memória
  assinar.py                # assinador de teste (signxml) — independente do verificador
  fabrica.py                # (modifica) montar_cte, digval, assinatura opcional
  core/test_assinatura.py  core/test_certificado.py  core/test_protocolo.py
  base/test_cadeia_icp.py  test_integracao_assinatura.py  test_xml_reais.py
```

---

### Task 1: Dependências, PKI de teste e assinador independente

**Files:**
- Modify: `pyproject.toml`, `tests/fabrica.py`
- Create: `tests/pki.py`, `tests/assinar.py`
- Test: `tests/test_assinar_helper.py`

**Interfaces:**
- Produces (`tests/pki.py`):
  - `@dataclass class Pki`: `raiz: x509.Certificate`, `raiz_chave: rsa.RSAPrivateKey`, `intermediaria: x509.Certificate`, `inter_chave`, `folha: x509.Certificate`, `folha_chave`
  - `gerar_pki(cnpj: str = "11222333000181", *, nome: str = "EMPRESA TESTE LTDA", inicio: datetime = datetime(2026, 1, 1, tzinfo=utc), fim: datetime = datetime(2027, 1, 1, tzinfo=utc), com_cnpj: bool = True) -> Pki` — folha com CN `"<nome>:<cnpj>"` e, se `com_cnpj`, `subjectAltName` com `otherName` OID `2.16.76.1.3.3` (UTF8String com o CNPJ); chaves RSA 2048.
  - `cert_pem(c) -> bytes`
- Produces (`tests/assinar.py`):
  - `assinar_xml(xml: bytes, pki: Pki, *, algoritmo: str = "sha1", chave_do_id: str | None = None) -> bytes` — assina o elemento `infNFe`/`infCte` (Reference `#NFe<chave>`/`#CTe<chave>`), insere `<Signature xmlns="http://www.w3.org/2000/09/xmldsig#">` como filha de `NFe`/`CTe` logo depois de `infNFe`/`infCte`, com `KeyInfo/X509Data/X509Certificate` da folha; `algoritmo` ∈ `{"sha1","sha256"}`.
- Produces (`tests/fabrica.py`): `montar_nfe(..., assinar: Pki | None = None, algoritmo_assinatura: str = "sha1", digval: str | None = None)` — se `assinar`, o `<NFe>` sai assinado; no `proc=True`, `protNFe/infProt/digVal` recebe o `DigestValue` da assinatura (se assinado) ou `digval` ou `"AAAA"`; novo `montar_cte(*, chave: str | None = None, dh_emi: str = "2026-11-10T10:00:00-03:00", cnpj: str = "11222333000181", proc: bool = False, assinar: Pki | None = None) -> bytes` — CT-e 4.00 mínimo (só o que a detecção exige: `infCte@versao/@Id`, `ide/{cUF,mod=57,dhEmi}`, `emit/CNPJ`, `emit/xNome`), chave de 44 dígitos com DV correto e modelo `57`.

- [ ] **Step 1: `pyproject.toml`** — adicionar `cryptography>=42` em `dependencies` e `signxml>=5` em `[project.optional-dependencies].dev`; rodar `.venv\Scripts\pip install -e .[dev]`. Expected: instala sem erro.
- [ ] **Step 2: Escrever testes que falham** em `tests/test_assinar_helper.py`:

```python
def test_pki_folha_tem_cnpj_no_san_e_no_cn():
    pki = gerar_pki("11222333000181")
    assert "11222333000181" in pki.folha.subject.rfc4514_string()
    assert pki.folha.issuer == pki.intermediaria.subject

def test_assinador_de_teste_gera_assinatura_valida_para_o_signxml():
    # prova de que o assinador é correto, com verificador de TERCEIROS (signxml)
    pki = gerar_pki()
    xml = assinar_xml(montar_nfe(), pki)
    XMLVerifier().verify(etree.fromstring(xml), x509_cert=cert_pem(pki.folha), expect_references=1,
                         ... )  # sha1 permitido via parâmetros do signxml 5; sha256 sem restrições

def test_montar_cte_tem_chave_modelo_57_e_dv_correto():
    c = montar_cte()
    # chave extraída do Id: len 44, [20:22] == "57", último dígito == dv_chave(chave[:43])
```

- [ ] **Step 3: Rodar** `.venv\Scripts\pytest tests/test_assinar_helper.py -v` — Expected: FAIL (ImportError).
- [ ] **Step 4: Implementar** `tests/pki.py` (cryptography `x509.CertificateBuilder`; AC raiz auto-assinada → intermediária → folha), `tests/assinar.py` e as extensões de `tests/fabrica.py` descritas em Interfaces. `assinar_xml` usa `signxml.XMLSigner(method=methods.enveloped, signature_algorithm=…, digest_algorithm=…, c14n_algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315")` com `signer.namespaces = {None: signxml.namespaces.ds}` (Signature sem prefixo, como a SEFAZ) e `id_attribute="Id"`; se o signxml 5 se recusar a assinar com SHA-1, passar a flag/`warnings` que ele documenta para algoritmos legados — o assinador **não pode** reutilizar código de `src/validador/` (independência é o ponto). Se, ainda assim, o formato (Signature sem prefixo, ordem dos filhos) não sair como o da SEFAZ, escrever o assinador à mão com `cryptography` + `hashlib` + `etree.tostring(method="c14n")` **e** manter o teste do Step 2 contra o `XMLVerifier` do signxml como prova.
- [ ] **Step 5: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 6: Commit** — `git add pyproject.toml tests && git commit -m "test: PKI de teste e assinador independente (signxml)"`.

---

### Task 2: Verificação XMLDSig (`core/assinatura.py`)

**Files:**
- Create: `src/validador/core/assinatura.py`
- Test: `tests/core/test_assinatura.py`

**Interfaces:**
- Consumes: `InfoDocumento` (`elemento_doc`, `elemento_inf`, `raiz`, `chave`, `tipo`), `Achado`, `Camada`, `Severidade` (plano 1); `Pki`, `assinar_xml`, `montar_nfe`, `montar_cte` (Task 1)
- Produces:
  - `DSIG = "http://www.w3.org/2000/09/xmldsig#"`
  - `@dataclass class ResultadoAssinatura`: `presente: bool`, `integra: bool` (digest **e** SignatureValue conferem **e** estrutura no padrão), `digest_informado: str | None`, `digest_calculado: str | None`, `certificado: x509.Certificate | None`
  - `verificar_assinatura(info: InfoDocumento) -> tuple[ResultadoAssinatura, list[Achado]]` — assina o `elemento_inf` do documento; `Signature` esperada = **única** filha direta de `elemento_doc`.
  - `verificar_signature(sig: etree._Element, alvo: etree._Element, id_esperado: str, fonte: str, codigo297: str | None, codigo298: str | None) -> tuple[ResultadoAssinatura, list[Achado]]` — núcleo reutilizado pelo protocolo (Task 4); `alvo` é o elemento referenciado.

Achados (camada `ASSINATURA`, fonte `"MOC 7.0 – assinatura digital (código a confirmar no MOC)"`):
- sem `Signature` → INFO "Documento não assinado" (`presente=False`).
- mais de uma `Signature` em `elemento_doc`, ou `Signature` que não seja filha direta do documento, ou `Reference@URI` ≠ `"#" + elemento_inf/@Id` → ERRO **298** (mensagem cita o motivo).
- algoritmos/transforms fora da lista aceita (Global Constraints), ou `KeyInfo/X509Data/X509Certificate` ausente/ilegível → ERRO **298**.
- `DigestValue` ≠ digest recalculado (SHA-1/SHA-256 do `etree.tostring(alvo, method="c14n")`, removendo antes `Signature` se estiver dentro do alvo) → ERRO **297**, mensagem "Assinatura difere do calculado: o XML foi alterado depois de assinado (digest informado X, calculado Y)".
- `SignatureValue` não verifica com a chave pública do certificado embutido, sobre `etree.tostring(SignedInfo, method="c14n")` (RSA PKCS#1 v1.5 com o hash do `SignatureMethod`) → ERRO **297**.
- Qualquer exceção interna de parse/base64 → o achado correspondente acima; **nunca** propagar.

- [ ] **Step 1: Escrever os testes que falham** (todos sobre `montar_nfe(assinar=pki)` salvo indicação):

```python
def test_documento_sem_assinatura_info():                 # montar_nfe() puro
    res, ach = verificar_assinatura(_info(montar_nfe()))
    assert not res.presente and [a.severidade for a in ach] == [Severidade.INFO]
    assert "não assinado" in ach[0].mensagem

@pytest.mark.parametrize("algo", ["sha1", "sha256"])
def test_assinatura_integra_nfe_cte(algo): ...            # NF-e e CT-e: integra, ach == [], certificado == pki.folha

def test_valor_alterado_apos_assinar_gera_297():          # xml.replace(b"<xProd>Produto 1", b"<xProd>Produto X")
    # res.integra False; um achado ERRO codigo "297" com "alterado depois de assinado"

def test_espaco_extra_dentro_do_infnfe_gera_297(): ...    # Review Focus 1 (inserir " " entre tags de infNFe)
def test_referencia_para_outro_id_gera_298(): ...         # Reference URI trocada por "#NFe000..." (Review Focus 2)
def test_duas_assinaturas_gera_298(): ...                 # duplicar <Signature> (Review Focus 2)
def test_assinatura_fora_do_documento_gera_298(): ...     # Signature movida para o root enviNFe (Review Focus 2)
def test_assinatura_com_prefixo_ds_tambem_integra(): ...  # reescrever prefixo SÓ se o assinador gerar com ds: (Review Focus 3); senão assinar com signer.namespaces padrão e marcar xfail documentado
def test_assinatura_em_nfeproc_e_enviNFe_integra(): ...   # proc=True e envi=True (Review Focus 3)
def test_algoritmo_fora_do_padrao_gera_298(): ...         # SignatureMethod trocado por rsa-sha512
def test_signaturevalue_corrompido_gera_297_sem_excecao():# base64 lixo e base64 truncado (Review Focus 5)
def test_x509certificate_ausente_ou_lixo_gera_298(): ...  # (Review Focus 5)
def test_digestvalue_vazio_gera_297_ou_298_sem_excecao(): # (Review Focus 5)
def test_assinatura_adulterada_so_no_signedinfo_gera_297(): ...
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/core/test_assinatura.py -v` — Expected: FAIL (ImportError).
- [ ] **Step 3: Implementar `verificar_assinatura` e `verificar_signature` em `src/validador/core/assinatura.py`.** Hash/c14n sempre a partir do elemento **dentro da árvore original** (`etree.tostring(el, method="c14n")` mantém os namespaces em escopo, como exigido pelo C14N inclusivo 1.0); chave pública extraída do `X509Certificate` (`x509.load_der_x509_certificate`); verificação com `public_key.verify(sig, signed_info_c14n, padding.PKCS1v15(), hash)`; comparação de digest em base64 normalizado. Trate `etree.XMLSyntaxError`, `binascii.Error`, `ValueError`, `InvalidSignature` e `cryptography` `UnsupportedAlgorithm` convertendo para os achados acima.
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS (todos).
- [ ] **Step 5: Commit** — `feat: verificação de assinatura XMLDSig (297/298)`.

---

### Task 3: Certificado do emitente e cadeia ICP-Brasil

**Files:**
- Create: `src/validador/core/certificado.py`, `src/validador/base/cadeia_icp.py`
- Test: `tests/core/test_certificado.py`, `tests/base/test_cadeia_icp.py`

**Interfaces:**
- Consumes: `Pki`/`gerar_pki` (Task 1); `InfoDocumento` (`dh_emi`, `elemento_inf`, `documento`); `Achado` (plano 1)
- Produces:
  - `class CadeiaICP`: `__init__(self, raizes: list[x509.Certificate], intermediarias: list[x509.Certificate])`; `@classmethod carregar(cls, pasta: Path) -> CadeiaICP` (aceita `.crt/.cer/.pem`, DER ou PEM, vários PEM por arquivo; auto-assinados vão para `raizes`, demais para `intermediarias`; arquivo ilegível é ignorado e anotado em `erros: list[str]`); `@classmethod vazia(cls) -> CadeiaICP`; `@property vazia: bool` (sem nenhuma raiz); `verificar(self, cert: x509.Certificate, em: datetime) -> str | None` — `None` se a cadeia chega a uma raiz carregada; senão a **razão em português** ("AC emissora não encontrada na base", "assinatura da AC X não confere", "AC X vencida em <data>", "cadeia com mais de 8 níveis"). Verifica assinatura de cada elo (RSA PKCS#1 v1.5 com `cert.signature_hash_algorithm`) e a validade de cada AC em `em`; **sem CRL**.
  - `cnpj_do_certificado(cert: x509.Certificate) -> str | None` — OID `2.16.76.1.3.3` em `subjectAltName.otherName` (valor UTF8String/PrintableString de 14 caracteres); fallback regex `:(\d{14})` no CN; `None` se não achar.
  - `titular_do_certificado(cert) -> str` — CN sem o sufixo `:<cnpj>`.
  - `achados_certificado(cert: x509.Certificate, info: InfoDocumento, cadeia: CadeiaICP) -> list[Achado]` — camada `ASSINATURA`, severidade AVISO, **sem código**:
    - validade: fora de `[not_valid_before, not_valid_after]` em `dh_emi` → "Certificado fora da validade na data de emissão (válido de X a Y)";
    - titular: raiz do CNPJ (8 primeiros) ≠ raiz de `emit/CNPJ` (ou do CPF quando o emitente é CPF: só compara se ambos forem CNPJ) → "Certificado pertence a outro titular (CNPJ do certificado X, emitente Y)"; certificado sem CNPJ extraível → "Não foi possível identificar o CNPJ no certificado (e-CPF?)";
    - cadeia: `cadeia.vazia` → "Base sem certificados da ICP-Brasil: cadeia não verificada"; senão `verificar(...) is not None` → "Cadeia de certificação não validada pela ICP-Brasil: <razão>".

- [ ] **Step 1: Testes que falham — `tests/base/test_cadeia_icp.py`:**

```python
def test_cadeia_valida_raiz_intermediaria_folha(): ...        # CadeiaICP([raiz],[inter]).verificar(folha, em) is None
def test_sem_intermediaria_na_base_falha_com_razao(): ...      # "AC emissora não encontrada"
def test_folha_assinada_por_outra_ac_falha(): ...              # duas PKIs; razão "assinatura da AC ... não confere"
def test_ac_vencida_na_data_de_emissao(): ...                  # PKI com fim < em → "vencida"
def test_carregar_pasta_der_e_pem_ignora_lixo(tmp_path): ...   # .crt DER, .pem, arquivo.txt lixo; raizes/intermediarias separadas; erros anotados
def test_vazia(): assert CadeiaICP.vazia().vazia
```

- [ ] **Step 2: Testes que falham — `tests/core/test_certificado.py`** (a `info` vem de `detectar(montar_nfe(...))`):

```python
def test_cnpj_do_certificado_via_san_e_fallback_cn(): ...      # com_cnpj True/False (fallback CN)
def test_certificado_sem_cnpj_gera_aviso_sem_excecao(): ...    # gerar_pki(com_cnpj=False) com CN sem ':cnpj' (Review Focus 4)
def test_validade_avaliada_na_data_de_emissao():               # Review Focus 4
    # cert válido 2026-01..2027-01: dhEmi 2026-11-10 → sem aviso; dhEmi 2025-06-01 → aviso "fora da validade";
    # cert já vencido HOJE mas válido na emissão (fim=2026-12-01, dhEmi=2026-11-10) → sem aviso de validade
def test_titular_diferente_do_emitente_gera_aviso(): ...       # emitente 99888777000155
def test_mesma_raiz_de_cnpj_filial_nao_gera_aviso(): ...       # certificado 11222333000181, emitente 11222333000262
def test_cadeia_vazia_e_cadeia_invalida_geram_aviso(): ...
def test_tudo_ok_sem_achados(): ...
```

- [ ] **Step 3: Rodar** `.venv\Scripts\pytest tests/base/test_cadeia_icp.py tests/core/test_certificado.py -v` — Expected: FAIL (ImportError).
- [ ] **Step 4: Implementar** os dois módulos conforme Interfaces (OID 2.16.76.1.3.3 em `x509.OtherName`; `dh_emi` naive → `tzinfo=timezone(timedelta(hours=-3))`).
- [ ] **Step 5: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 6: Commit** — `feat: certificado do emitente e cadeia ICP-Brasil offline`.

---

### Task 4: Protocolo de autorização (`core/protocolo.py`)

**Files:**
- Create: `src/validador/core/protocolo.py`
- Test: `tests/core/test_protocolo.py`

**Interfaces:**
- Consumes: `InfoDocumento` (`tipo`, `raiz`, `chave`, `dh_emi`), `ResultadoAssinatura`, `verificar_signature` (Task 2); `montar_nfe(proc=True, assinar=…, digval=…)`, `montar_cte(proc=True)` (Task 1)
- Produces: `verificar_protocolo(info: InfoDocumento, ass: ResultadoAssinatura) -> list[Achado]` — camada `PROTOCOLO`, fonte `"MOC 7.0 – protocolo de autorização"`, **nenhum código de rejeição**.

Regras (por `TipoDocumento`):
- `NFE`/`CTE` (sem `*Proc`): se **assinado** → AVISO "XML sem protocolo de autorização (a maioria dos ERPs não importa)"; se não assinado → nada.
- `NFE_PROC`/`CTE_PROC`: sem `protNFe`/`protCTe` → ERRO "<proc> sem protocolo de autorização"; `infProt/chNFe` (`chCTe`) ≠ `info.chave` → ERRO "Protocolo pertence a outra nota (chave X no protocolo, Y no documento)"; documento assinado e `digVal` ≠ `ass.digest_informado` → ERRO "Digest do protocolo (digVal) difere do digest da assinatura: o XML foi alterado depois de autorizado"; documento **não** assinado dentro de `*Proc` → AVISO "Documento autorizado sem assinatura do emitente"; `cStat` fora de `{"100","150"}` → AVISO "Protocolo com cStat X (<xMotivo>): documento não autorizado"; `nProt` ausente ou não 15 dígitos → AVISO; `dhRecbto` < `dhEmi` → AVISO "dhRecbto anterior à emissão".
- Se `protNFe`/`protCTe` tiver filha `Signature`: verificar com `verificar_signature(sig, infProt, id_esperado=infProt/@Id, ..., codigo297=None, codigo298=None)`; qualquer problema → AVISO "Assinatura do protocolo não confere" (sem código).
- `ENVI_NFE`: nenhuma verificação de protocolo.

- [ ] **Step 1: Testes que falham:**

```python
def test_nfeproc_assinado_e_coerente_sem_achados(): ...        # montar_nfe(proc=True, assinar=pki) → []
def test_cteproc_coerente_sem_achados(): ...                   # montar_cte(proc=True, assinar=pki)
def test_nfe_assinada_sem_protocolo_aviso(): ...               # montar_nfe(assinar=pki)
def test_nfe_sem_assinatura_nem_protocolo_nada(): ...          # pré-transmissão: []
def test_protocolo_de_outra_chave_erro_sem_codigo(): ...       # chNFe trocada (Review Focus 6)
def test_digval_diferente_do_digest_erro(): ...                # digval="XXXX" com documento assinado (Review Focus 6)
def test_cstat_nao_autorizado_aviso(): ...                     # cStat 110
def test_nprot_invalido_e_dhrecbto_anterior_aviso(): ...
def test_proc_sem_prot_erro(): ...                             # remover protNFe
def test_assinatura_do_protocolo_adulterada_aviso(): ...       # Signature em protNFe assinada por assinar_xml-like; alterar → AVISO
def test_nenhum_achado_de_protocolo_tem_codigo(): ...
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/core/test_protocolo.py -v` — Expected: FAIL (ImportError).
- [ ] **Step 3: Implementar `verificar_protocolo`** (`protNFe`/`protCTe` são filhos diretos de `raiz`; namespaces via `{*}`).
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: verificação de protocolo de autorização`.

---

### Task 5: Integração no pipeline e na CLI

**Files:**
- Modify: `src/validador/validador.py`, `src/validador/cli.py` (só se necessário), `tests/conftest.py`
- Test: `tests/test_integracao_assinatura.py`

**Interfaces:**
- Consumes: Tasks 2–4; `Ambiente`, `_pipeline` (plano 1)
- Produces: `Ambiente.cadeia: CadeiaICP` (campo com `field(default_factory=CadeiaICP.vazia)`, depois de `erros_importacao`); `Ambiente.padrao()` carrega `CadeiaICP.carregar(pasta_embutida() / "certificados" / "icp-brasil")` (pasta ausente → `vazia()`).
- Ordem no `_pipeline`, depois de `executar_regras` e antes de `provavel_rejeicao`: `verificar_assinatura` → se `presente` e `certificado`: `achados_certificado` → se `integra`: INFO camada `ASSINATURA` `"Assinatura do emitente íntegra (titular: <titular>, CNPJ <cnpj>)"` (fonte `"MOC 7.0 – assinatura digital"`) → `verificar_protocolo`.

- [ ] **Step 1: Testes que falham** em `tests/test_integracao_assinatura.py` (fixture `amb` do plano 1, com `amb.cadeia = CadeiaICP([pki.raiz], [pki.intermediaria])`):

```python
def test_nfeproc_assinado_sem_erros_e_com_info_de_assinatura(amb): ...    # tem_erro False; INFO "Assinatura do emitente íntegra"
def test_xml_alterado_apos_assinar_aponta_297_como_provavel_rejeicao(amb): ...  # provavel_rejeicao.codigo_rejeicao == "297" (sem erros de XSD/regra)
def test_nfe_nao_assinada_gera_apenas_info(amb): ...                       # mesmo comportamento do plano 1 + INFO "não assinado"
def test_cadeia_vazia_no_ambiente_gera_aviso_nao_erro(amb): ...
def test_cli_mostra_assinatura(monkeypatch, amb, tmp_path, capsys): ...    # saída contém "Assinatura do emitente íntegra"
def test_pipeline_nunca_levanta_com_assinatura_corrompida(amb): ...        # SignatureValue lixo → ERRO 297/298 no resultado, sem "Erro interno"
```

- [ ] **Step 2: Rodar** `.venv\Scripts\pytest tests/test_integracao_assinatura.py -v` — Expected: FAIL.
- [ ] **Step 3: Implementar a integração** conforme Interfaces; atualizar `Ambiente.padrao()`.
- [ ] **Step 4: Rodar** o mesmo comando — Expected: PASS.
- [ ] **Step 5: Suíte completa no fechamento:** `.venv\Scripts\pytest -q` — Expected: todos PASS (os testes do plano 1 continuam verdes; o INFO "não assinado" não altera `tem_erro` nem o símbolo ✔ da CLI).
- [ ] **Step 6: Commit** — `feat: assinatura, certificado e protocolo no pipeline`.

---

### Task 6: Certificados ICP-Brasil embutidos

**Files:**
- Create: `tools/atualizar_certificados.py`, `base_embutida/certificados/icp-brasil/*.crt` (gerado)
- Test: `tests/base/test_cadeia_embutida.py`

**Interfaces:**
- Consumes: `CadeiaICP.carregar` (Task 3)
- Produces: `tools/atualizar_certificados.py <zip-ou-url>` — script do mantenedor (único ponto com rede; **não** faz parte do app): lê o pacote público de ACs da ICP-Brasil (ITI), mantém só `.crt/.cer/.pem` válidos, grava em `base_embutida/certificados/icp-brasil/` e imprime a contagem de raízes/intermediárias.

- [ ] **Step 1: PARAR e pedir autorização ao usuário** para baixar o pacote público de certificados das ACs credenciadas do ITI (arquivo, origem e tamanho aproximado informados na pergunta; origem de referência: portal `acraiz.icpbrasil.gov.br`, pacote "ACcompactado.zip" — confirmar o endereço atual no portal antes de baixar). Se o usuário preferir, ele baixa o zip e informa o caminho local.
- [ ] **Step 2: Teste que falha** `tests/base/test_cadeia_embutida.py` (`skipif` pasta sem certificados): `CadeiaICP.carregar(pasta)` tem ≥ 1 raiz e ≥ 1 intermediária; toda raiz é auto-assinada **e a própria assinatura confere**; `erros` vazio ou apenas arquivos sabidamente ilegíveis listados no teste.
- [ ] **Step 3: Implementar `tools/atualizar_certificados.py`**, rodá-lo com o zip autorizado e commitar os `.crt` gerados.
- [ ] **Step 4: Rodar** `.venv\Scripts\pytest tests/base/test_cadeia_embutida.py -v` — Expected: PASS.
- [ ] **Step 5: Commit** — `feat: certificados raiz e intermediários da ICP-Brasil embutidos`.

---

### Task 7: Validação com XMLs reais (fornecidos pelo usuário) e README

**Files:**
- Create: `tests/test_xml_reais.py`
- Modify: `README.md`

**Interfaces:**
- Consumes: `validar_pasta`, `Ambiente.padrao()` (Task 5)
- Produces: teste opcional controlado pela variável de ambiente `VALIDADOR_XML_REAIS` (pasta **fora do repositório**).

- [ ] **Step 1: PARAR e pedir ao usuário** uma pasta com alguns XMLs **autorizados e válidos** reais (NF-e de venda, NF-e de compra/terceiros, NFC-e, CT-e, de emissores/ERPs diferentes), mantida fora do repositório; nenhum será copiado nem commitado. Esta etapa é a que valida o C14N/assinatura contra assinadores reais.
- [ ] **Step 2: Escrever `tests/test_xml_reais.py`** (`skipif` sem a variável): para cada XML da pasta, `validar_arquivo` não produz achado `Erro interno`, nenhum achado de camada `ASSINATURA` com severidade ERRO e nenhum `PROTOCOLO` ERRO; imprime (via `-s`) o resumo por arquivo.
- [ ] **Step 3: Rodar** `$env:VALIDADOR_XML_REAIS="<pasta>"; .venv\Scripts\pytest tests/test_xml_reais.py -v -s` — Expected: PASS. **Se falhar, é bug do verificador (não dos XMLs): corrigir com teste que reproduz antes** (systematic-debugging) e relatar ao usuário o que era.
- [ ] **Step 4: README** — acrescentar à tabela do que valida: assinatura (297/298), certificado (validade na emissão, titular, cadeia ICP-Brasil — AVISO), protocolo; atualizar o "Status" (assinatura e protocolo prontos; **sem** verificação de revogação/CRL); informar que o certificado A1 do usuário não é usado.
- [ ] **Step 5: Suíte completa** — `.venv\Scripts\pytest -q` — Expected: PASS.
- [ ] **Step 6: Commit e push** — `git branch --show-current` (deve ser `main`), `git status`, `git add tests README.md && git commit -m "docs/test: validação com XMLs reais e README do plano 2"`; push só depois de o usuário confirmar.
