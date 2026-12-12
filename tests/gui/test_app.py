from validador.base.registro import RegistroBase
from validador.gui import app
from validador.validador import Ambiente


def test_selftest_ok_com_base_embutida(capsys):
    assert app.main(["--selftest"]) == 0
    assert "selftest ok:" in capsys.readouterr().out


def test_selftest_falha_sem_pacotes(monkeypatch, capsys):
    real = Ambiente.padrao

    def vazio(*a, **k):
        amb = real(*a, **k)
        amb.registro = RegistroBase([])
        return amb
    monkeypatch.setattr(Ambiente, "padrao", staticmethod(vazio))
    assert app.main(["--selftest"]) == 1
    assert "selftest ok" not in capsys.readouterr().out


def test_main_sem_flags_chama_freeze_support_primeiro_e_abre_caminhos(monkeypatch, tmp_path):
    ordem = []
    monkeypatch.setattr(app.multiprocessing, "freeze_support", lambda: ordem.append("freeze"))

    class FakeApp:
        def __init__(self, argv):
            ordem.append("qapp")

        def exec(self):
            ordem.append("exec")
            return 7

    class FakeJanela:
        def __init__(self, amb, config, pasta, **kw):
            ordem.append("janela")

        def show(self):
            ordem.append("show")

        def statusBar(self):
            class S:
                def showMessage(self, *a):
                    ordem.append("status")
            return S()

        def mostrar_avisos_iniciais(self):
            ordem.append("avisos")
            return []

        def abrir_caminhos(self, caminhos):
            ordem.append(("abrir", caminhos))

    monkeypatch.setattr(app, "QApplication", FakeApp)
    monkeypatch.setattr(app, "JanelaPrincipal", FakeJanela)
    monkeypatch.setattr(app, "pasta_dados", lambda: (tmp_path, True))
    monkeypatch.setattr(app.Ambiente, "padrao", staticmethod(lambda **k: None))
    assert app.main([str(tmp_path / "a.xml")]) == 7
    assert ordem[0] == "freeze" and ordem[1] == "qapp"
    assert ("abrir", [tmp_path / "a.xml"]) in ordem and "show" in ordem


def test_main_mostra_avisos_iniciais_entre_show_e_abrir(monkeypatch, tmp_path):
    ordem = []
    monkeypatch.setattr(app.multiprocessing, "freeze_support", lambda: None)

    class FakeApp:
        def __init__(self, argv):
            pass

        def exec(self):
            return 0

    class FakeJanela:
        def __init__(self, *a, **k):
            pass

        def show(self):
            ordem.append("show")

        def statusBar(self):
            raise AssertionError("portátil: sem mensagem")

        def mostrar_avisos_iniciais(self):
            ordem.append("avisos")
            return []

        def abrir_caminhos(self, caminhos):
            ordem.append("abrir")

    monkeypatch.setattr(app, "QApplication", FakeApp)
    monkeypatch.setattr(app, "JanelaPrincipal", FakeJanela)
    monkeypatch.setattr(app, "pasta_dados", lambda: (tmp_path, True))
    monkeypatch.setattr(app.Ambiente, "padrao", staticmethod(lambda **k: None))
    app.main([str(tmp_path / "a.xml")])
    assert ordem == ["show", "avisos", "abrir"]
