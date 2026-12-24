#!/usr/bin/env python3

from scripts.captura_janelas import CapturaJanelas

# NextPlay Recorder
# Desenvolvido pela NextPlay Studios
# Criador: Fernando Mendes
# Versao: 0.1.0

import gi
import os
import subprocess
from pathlib import Path

gi.require_version("Gtk", "3.0")

from gi.repository import Gtk, Gdk, GLib

from scripts.motor_gravacao import MotorGravacao
from scripts.config import carregar_config, salvar_config
import shutil
import time

VERSAO = "0.7.1"
PASTA = Path(__file__).resolve().parent

# Pasta padrao para as futuras gravacoes.
GRAVACOES = Path.home() / "NextPlayRecorder" / "Gravacoes"
GRAVACOES.mkdir(parents=True, exist_ok=True)


# Identidade visual do programa.
CSS = """
window {
    background-color: #0b1220;
    color: #f1f5f9;
}

label {
    color: #f1f5f9;
}

.titulo {
    font-size: 24px;
    font-weight: bold;
}

.subtitulo {
    color: #94a3b8;
    font-size: 12px;
}

.secao {
    color: #94a3b8;
    font-size: 12px;
    font-weight: bold;
}

.painel {
    background-color: #152238;
    border: 1px solid #263b55;
    border-radius: 8px;
    padding: 14px;
}

.preview {
    background-color: #080f1c;
    border: 1px solid #253b57;
    border-radius: 10px;
}

.cronometro {
    font-size: 38px;
    font-weight: bold;
    color: #ffffff;
}

button {
    background-image: none;
    background-color: #152238;
    color: #f1f5f9;
    border: 1px solid #263b55;
    border-radius: 7px;
    padding: 10px;
    box-shadow: none;
    text-shadow: none;
}

button:hover {
    background-color: #1e3a5f;
    border-color: #64748b;
}

button:checked {
    background-color: #1e3a5f;
    border-color: #38bdf8;
    color: #ffffff;
}

.gravar {
    background-color: #2563eb;
    border-color: #38bdf8;
    font-size: 17px;
    font-weight: bold;
    padding: 15px;
}

.gravar:hover {
    background-color: #38bdf8;
}

combobox button {
    background-color: #101c30;
}

switch:checked {
    background-color: #2563eb;
}


.gravando {
    background-image: none;
    background-color: #b91c1c;
    border-color: #ef4444;
    color: #ffffff;
}

.gravando:hover {
    background-color: #dc2626;
}

switch {
    background-image: none;
    background-color: #263b55;
    border-color: #334e70;
    border-radius: 20px;
}

switch slider {
    background-image: none;
    background-color: #f1f5f9;
    border-radius: 20px;
}

switch:checked {
    background-color: #2563eb;
}

button:hover {
    border-color: #38bdf8;
}


scale trough {
    background-color: #263b55;
    border-radius: 8px;
    min-height: 8px;
}

scale highlight {
    background-color: #2563eb;
    border-radius: 8px;
}

scale slider {
    background-image: none;
    background-color: #60a5fa;
    border: 1px solid #38bdf8;
    border-radius: 20px;
    min-width: 16px;
    min-height: 16px;
}

dialog {
    background-color: #0b1220;
}

separator {
    background-color: #253b57;
}


/* Corrige os menus suspensos brancos. */

menu,
.menu,
.context-menu,
combobox popup,
popover,
popover.background {
    background-image: none;
    background-color: #152238;
    color: #f1f5f9;
    border: 1px solid #334e70;
    border-radius: 8px;
}

menuitem,
menuitem label,
menuitem cellview,
combobox cellview {
    background-image: none;
    color: #f1f5f9;
}

menuitem {
    background-color: #152238;
    padding: 10px 14px;
}

menuitem:hover,
menuitem:selected,
menuitem:active {
    background-color: #2563eb;
    color: #ffffff;
}

menuitem:hover label,
menuitem:selected label {
    color: #ffffff;
}

combobox button {
    background-image: none;
    background-color: #1e3a5f;
    color: #f1f5f9;
    border: 1px solid #334e70;
    border-radius: 8px;
    padding: 8px;
}

combobox button:hover {
    background-color: #254b78;
    border-color: #38bdf8;
}

combobox arrow {
    color: #60a5fa;
}

treeview.view {
    background-color: #152238;
    color: #f1f5f9;
}

treeview.view:selected {
    background-color: #2563eb;
    color: #ffffff;
}

/* Seletor moderno de janelas. */

.seletor-janelas {
    background-color: #0b1220;
    color: #f1f5f9;
}

.titulo-seletor {
    font-size: 23px;
    font-weight: bold;
    color: #f1f5f9;
}

.descricao-seletor {
    font-size: 13px;
    color: #94a3b8;
}

.pesquisa-janelas {
    background-image: none;
    background-color: #152238;
    color: #f1f5f9;
    border: 1px solid #334e70;
    border-radius: 9px;
    padding: 10px;
    caret-color: #ffffff;
}

.pesquisa-janelas:focus {
    border-color: #38bdf8;
}

.lista-janelas {
    background-color: #0b1220;
    border: none;
}

.cartao-janela {
    background-color: #152238;
    border: 1px solid #263b55;
    border-radius: 12px;
    margin: 4px 2px;
    padding: 12px;
    color: #f1f5f9;
}

.cartao-janela:hover {
    background-color: #1b304c;
    border-color: #60a5fa;
}

.cartao-janela:selected {
    background-color: #1e3a5f;
    border-color: #38bdf8;
}

.nome-janela {
    font-size: 14px;
    font-weight: bold;
    color: #f1f5f9;
}

.dimensoes-janela {
    font-size: 12px;
    color: #94a3b8;
}

.icone-janela {
    background-color: #0b1220;
    color: #60a5fa;
    border-radius: 10px;
    padding: 12px;
}

.botao-primario {
    background-image: none;
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #3b82f6;
    border-radius: 9px;
    padding: 10px 18px;
}

.botao-primario:hover {
    background-color: #1d4ed8;
}

.botao-primario:disabled {
    background-color: #263b55;
    color: #94a3b8;
}

scrollbar {
    background-color: #0b1220;
}

scrollbar slider {
    background-color: #334e70;
    border-radius: 8px;
    min-width: 7px;
}



.controle-flutuante {
    background-color: #0b1220;
    border: 1px solid #38bdf8;
    border-radius: 14px;
    color: #f1f5f9;
}

.play-flutuante {
    background-image: none;
    background-color: #2563eb;
    color: white;
    border: 1px solid #60a5fa;
    border-radius: 24px;
    min-width: 38px;
    min-height: 38px;
    padding: 4px;
}

.play-flutuante:hover {
    background-color: #1d4ed8;
}

.play-ativo {
    background-color: #dc2626;
    border-color: #f87171;
}

.play-ativo:hover {
    background-color: #b91c1c;
}



.abas-configuracoes {
    background-color: #0b1220;
    border: none;
    color: #f1f5f9;
}

.abas-configuracoes header {
    background-color: #152238;
    border: none;
}

.abas-configuracoes tab {
    background-color: #152238;
    color: #94a3b8;
    padding: 12px 24px;
}

.abas-configuracoes tab:checked {
    background-color: #2563eb;
    color: #ffffff;
}

.abas-configuracoes tab label {
    color: #f1f5f9;
}

.cartao-configuracao {
    background-color: #152238;
    border: 1px solid #334e70;
    border-radius: 12px;
    padding: 16px;
}

.cartao-configuracao switch {
    background-color: #334155;
    border-radius: 20px;
}

.cartao-configuracao switch:checked {
    background-color: #2563eb;
}

.cartao-configuracao switch slider {
    background-color: #ffffff;
    background-image: none;
    border-radius: 20px;
}

.controle-flutuante {
    background-color: #0b1220;
    border: 1px solid #38bdf8;
    border-radius: 40px;
}

.play-flutuante {
    min-width: 42px;
    min-height: 42px;
    border-radius: 40px;
    padding: 4px;
    background-image: none;
    background-color: #2563eb;
    color: #ffffff;
}

.play-flutuante.play-ativo {
    background-color: #dc2626;
}



/* Controle flutuante sem moldura quadrada. */

window.controle-flutuante {
    background-color: transparent;
    background-image: none;
    border: none;
    box-shadow: none;
}

button.play-flutuante,
button.play-flutuante:hover,
button.play-flutuante:active,
button.play-flutuante.play-ativo {
    background-color: transparent;
    background-image: none;
    border: none;
    box-shadow: none;
    padding: 0;
    margin: 0;
    min-width: 154px;
    min-height: 48px;
}

/* Configuracoes premium. */

.config-premium {
    background-color: #0b1220;
    color: #f1f5f9;
}

.cabecalho-config {
    background-color: #152238;
    border: 1px solid #263b55;
    border-radius: 14px;
    padding: 18px;
}

.cabecalho-config image {
    color: #60a5fa;
}

.titulo-config-premium {
    color: #f8fafc;
    font-size: 25px;
    font-weight: bold;
}

.subtitulo-config-premium {
    color: #94a3b8;
    font-size: 12px;
}

.abas-configuracoes {
    background-color: #0b1220;
    border: none;
}

.abas-configuracoes header {
    background-color: #101b2c;
    border: none;
    padding: 6px;
}

.abas-configuracoes tab {
    background-color: #101b2c;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 8px 12px;
    margin: 3px;
    color: #94a3b8;
}

.abas-configuracoes tab:hover {
    background-color: #152238;
    color: #ffffff;
}

.abas-configuracoes tab:checked {
    background-color: #1e3a5f;
    border-color: #3b82f6;
    color: #ffffff;
}

.abas-configuracoes tab image {
    color: #60a5fa;
}

.abas-configuracoes tab label {
    color: #e2e8f0;
    font-weight: bold;
}

.cartao-configuracao {
    background-color: #152238;
    border: 1px solid #334e70;
    border-radius: 14px;
    padding: 18px;
}

.cartao-configuracao image {
    color: #60a5fa;
}

.config-premium switch {
    background-color: #334155;
    border: 1px solid #475569;
    border-radius: 20px;
}

.config-premium switch:checked {
    background-color: #2563eb;
    border-color: #60a5fa;
}

.config-premium switch slider {
    background-color: #ffffff;
    background-image: none;
    border: none;
    border-radius: 20px;
    min-width: 20px;
    min-height: 20px;
}

.config-premium scale trough {
    background-color: #263b55;
    min-height: 7px;
    border-radius: 10px;
}

.config-premium scale highlight {
    background-color: #3b82f6;
    border-radius: 10px;
}

.config-premium scale slider {
    background-color: #e0f2fe;
    border: 2px solid #60a5fa;
    min-width: 17px;
    min-height: 17px;
    border-radius: 20px;
}

.config-premium button.botao-primario {
    background-color: #2563eb;
    color: #ffffff;
    border-radius: 9px;
    padding: 10px 24px;
}

\n
menu.menu-flutuante {
    background-color: #0b1220;
    background-image: none;
    border: 1px solid #334e70;
    border-radius: 12px;
    padding: 7px;
}

.menu-flutuante menuitem {
    background-color: #0b1220;
    color: #f1f5f9;
    border-radius: 7px;
    padding: 11px 18px;
}

.menu-flutuante menuitem:hover {
    background-color: #1e3a5f;
    color: #ffffff;
}

.menu-flutuante menuitem:disabled label {
    color: #64748b;
}

.menu-flutuante separator {
    background-color: #263b55;
    min-height: 1px;
    margin: 5px;
}
\n
/* Redesign completo das Configuracoes (v0.7.1) */
.config-dialog {
    background-color: #0b1220;
    color: #f1f5f9;
}

.config-sidebar {
    background-color: #0f172a;
    border-right: 1px solid #1e293b;
    padding: 12px 8px;
}

.config-nav-btn {
    background-image: none;
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 14px;
    margin: 2px 4px;
    color: #94a3b8;
    font-weight: bold;
    font-size: 13px;
}

.config-nav-btn:hover {
    background-color: #162033;
    color: #f1f5f9;
    border-color: #24354f;
}

.config-nav-btn:checked {
    background-color: #1e3a5f;
    color: #ffffff;
    border-color: #38bdf8;
}

.config-header-card {
    background-color: #111c30;
    border-bottom: 1px solid #1e293b;
    padding: 16px 20px;
}

.config-section-title {
    color: #38bdf8;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
    margin-bottom: 2px;
}

.config-card {
    background-color: #131f35;
    border: 1px solid #223450;
    border-radius: 12px;
    padding: 14px 16px;
}

.config-card-title {
    color: #f8fafc;
    font-size: 13.5px;
    font-weight: bold;
}

.config-card-desc {
    color: #94a3b8;
    font-size: 12px;
}

.config-value-badge {
    background-color: #1e3a5f;
    color: #7dd3fc;
    border: 1px solid #2d5488;
    border-radius: 8px;
    padding: 3px 9px;
    font-size: 12px;
    font-weight: bold;
}

.config-footer {
    background-color: #0f172a;
    border-top: 1px solid #1e293b;
    padding: 12px 18px;
}

.config-btn-ghost {
    background-image: none;
    background-color: #162238;
    color: #cbd5e1;
    border: 1px solid #2a3f5f;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: bold;
}

.config-btn-ghost:hover {
    background-color: #1e2f4c;
    color: #ffffff;
}

.config-btn-save {
    background-image: none;
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #38bdf8;
    border-radius: 8px;
    padding: 8px 22px;
    font-weight: bold;
}

.config-btn-save:hover {
    background-color: #1d4ed8;
}
\n
/* Remove qualquer fundo branco do tema do sistema nas Configuracoes */
.config-dialog,
.config-dialog scrolledwindow,
.config-dialog viewport,
.config-dialog stack,
.config-dialog box {
    background-color: #0b1220;
    background-image: none;
}

.config-dialog .config-sidebar {
    background-color: #0f172a;
    border-right: 1px solid #1e293b;
}

.config-dialog .config-header-card {
    background-color: #111c30;
    border-bottom: 1px solid #1e293b;
}

.config-dialog .config-card {
    background-color: #152238;
    border: 1px solid #263b55;
    border-radius: 12px;
    padding: 14px 16px;
}

.config-dialog .config-footer {
    background-color: #0f172a;
    border-top: 1px solid #1e293b;
}

"""



class SeletorRegiao(Gtk.Window):
    """Overlay transparente em tela cheia para selecionar uma área retangular."""

    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_decorated(False)
        self.set_keep_above(True)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_app_paintable(True)
        self.fullscreen()

        tela = self.get_screen()
        visual = tela.get_rgba_visual()
        if visual and tela.is_composited():
            self.set_visual(visual)

        self.inicio = None
        self.atual = None
        self.regiao_selecionada = None

        self.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
            | Gdk.EventMask.KEY_PRESS_MASK
        )

        self.connect("draw", self.desenhar)
        self.connect("button-press-event", self.pressionar)
        self.connect("motion-notify-event", self.mover)
        self.connect("button-release-event", self.soltar)
        self.connect("key-press-event", self.teclar)
        self.connect("realize", self.definir_cursor)

    def definir_cursor(self, widget):
        janela = widget.get_window()
        if janela:
            janela.set_cursor(
                Gdk.Cursor.new_from_name(widget.get_display(), "crosshair")
            )

    def _retangulo(self):
        if not self.inicio or not self.atual:
            return None
        x1, y1 = self.inicio
        x2, y2 = self.atual
        x = int(min(x1, x2))
        y = int(min(y1, y2))
        w = int(abs(x2 - x1))
        h = int(abs(y2 - y1))
        return (x, y, w, h)

    def desenhar(self, widget, ctx):
        import cairo
        aloc = widget.get_allocation()
        # Escurecimento leve da tela inteira
        ctx.set_operator(cairo.OPERATOR_SOURCE)
        ctx.set_source_rgba(0.02, 0.04, 0.08, 0.42)
        ctx.rectangle(0, 0, aloc.width, aloc.height)
        ctx.fill()

        ret = self._retangulo()
        if ret and ret[2] > 2 and ret[3] > 2:
            x, y, w, h = ret
            # Limpa o interior para mostrar a area real
            ctx.set_operator(cairo.OPERATOR_CLEAR)
            ctx.rectangle(x, y, w, h)
            ctx.fill()

            # Borda azul destaque
            ctx.set_operator(cairo.OPERATOR_OVER)
            ctx.set_source_rgba(0.22, 0.74, 0.97, 0.95)
            ctx.set_line_width(2.0)
            ctx.rectangle(x, y, w, h)
            ctx.stroke()

            # Etiqueta com dimensoes
            texto = f"{w} × {h} px"
            ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(12)
            ext = ctx.text_extents(texto)
            tx = x + 6
            ty = y - 8 if y > 24 else y + 20
            ctx.set_source_rgba(0.05, 0.09, 0.16, 0.9)
            ctx.rectangle(tx - 4, ty - 14, ext.width + 10, 20)
            ctx.fill()
            ctx.set_source_rgb(0.95, 0.97, 1.0)
            ctx.move_to(tx, ty)
            ctx.show_text(texto)
        else:
            # Instrucao central
            ctx.set_operator(cairo.OPERATOR_OVER)
            msg = "Arraste para selecionar a região  •  ESC para cancelar"
            ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(16)
            ext = ctx.text_extents(msg)
            cx = (aloc.width - ext.width) / 2
            cy = (aloc.height - ext.height) / 2
            ctx.set_source_rgba(0.05, 0.09, 0.16, 0.88)
            ctx.rectangle(cx - 18, cy - 22, ext.width + 36, 40)
            ctx.fill()
            ctx.set_source_rgb(0.95, 0.97, 1.0)
            ctx.move_to(cx, cy + 4)
            ctx.show_text(msg)

        return False

    def pressionar(self, widget, evento):
        if evento.button == 3:
            self.regiao_selecionada = None
            Gtk.main_quit()
            return True
        if evento.button == 1:
            self.inicio = (evento.x_root, evento.y_root)
            self.atual = (evento.x_root, evento.y_root)
            self.queue_draw()
        return True

    def mover(self, widget, evento):
        if self.inicio:
            self.atual = (evento.x_root, evento.y_root)
            self.queue_draw()
        return True

    def soltar(self, widget, evento):
        if evento.button == 1 and self.inicio:
            self.atual = (evento.x_root, evento.y_root)
            ret = self._retangulo()
            if ret and ret[2] >= 20 and ret[3] >= 20:
                self.regiao_selecionada = ret
            else:
                self.regiao_selecionada = None
            Gtk.main_quit()
        return True

    def teclar(self, widget, evento):
        if evento.keyval == Gdk.KEY_Escape:
            self.regiao_selecionada = None
            Gtk.main_quit()
            return True
        return False


def escolher_regiao():
    seletor = SeletorRegiao()
    seletor.show_all()
    Gtk.main()
    resultado = seletor.regiao_selecionada
    seletor.destroy()
    while Gtk.events_pending():
        Gtk.main_iteration()
    return resultado


class Recorder(Gtk.Window):

    def __init__(self):

        super().__init__(title="NextPlay Recorder")

        self.set_default_size(800, 640)
        self.motor = MotorGravacao()
        self.config = carregar_config()
        self.flutuante = None
        self.flutuante_ativo = bool(self.config.get("flutuante_ativo", False))
        self.flutuante_iniciando = False
        GLib.idle_add(self.preparar_flutuante)

        # Preferencias iniciais de audio e video (carregadas do JSON).
        self.fonte_microfone = self.config.get("fonte_microfone")
        self.volume_sistema = int(self.config.get("volume_sistema", 100))
        self.volume_microfone = int(self.config.get("volume_microfone", 100))
        self.finalizando = False
        self.limite_finalizacao = None
        self.modo = self.config.get("modo", "Tela inteira")
        self.janela_selecionada = None
        self.regiao_selecionada = None
        self.botoes_modo = []
        self.connect("delete-event", self.ao_fechar)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(14)

        self.connect("destroy", Gtk.main_quit)

        # Carrega o tema visual.
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode("utf-8"))

        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Carrega o icone oficial.
        icone = PASTA / "assets/icons/recorder.svg"

        if icone.exists():
            self.set_icon_from_file(str(icone))

        # Container principal.
        principal = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=14
        )

        self.add(principal)

        # Cabecalho da NextPlay Studios.
        cabecalho = Gtk.Box(spacing=12)

        imagem = Gtk.Image.new_from_file(str(icone))
        imagem.set_pixel_size(48)

        cabecalho.pack_start(imagem, False, False, 0)

        marca = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=3
        )

        marca.pack_start(
            self.texto("NextPlay Recorder", "titulo"),
            False, False, 0
        )

        marca.pack_start(
            self.texto(
                "NEXTPLAY STUDIOS",
                "subtitulo"
            ),
            False, False, 0
        )

        cabecalho.pack_start(marca, True, True, 0)

        principal.pack_start(cabecalho, False, False, 0)
        principal.pack_start(Gtk.Separator(), False, False, 0)

        # Selecao do modo de captura.
        principal.pack_start(
            self.texto("MODO DE CAPTURA", "secao"),
            False, False, 0
        )

        modos = Gtk.Box(spacing=10)

        primeiro = None

        for nome, simbolo in [
            ("Tela inteira", "video-display-symbolic"),
            ("Janela", "window-new-symbolic"),
            ("Região", "edit-cut-symbolic")
        ]:

            botao = Gtk.RadioButton.new_from_widget(primeiro)
            botao.set_mode(False)

            conteudo = Gtk.Box(spacing=8)

            conteudo.pack_start(
                Gtk.Image.new_from_icon_name(
                    simbolo, Gtk.IconSize.BUTTON
                ),
                False, False, 0
            )

            conteudo.pack_start(
                Gtk.Label(label=nome),
                True, True, 0
            )

            botao.add(conteudo)

            if primeiro is None:
                primeiro = botao
            if nome == self.modo:
                botao.set_active(True)

            botao.connect("toggled", self.alterar_modo, nome)

            self.botoes_modo.append(botao)
            modos.pack_start(botao, True, True, 0)

        principal.pack_start(modos, False, False, 0)

        # Painel reservado para a futura captura.
        preview = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )

        preview.get_style_context().add_class("preview")
        preview.set_size_request(-1, 140)
        preview.set_valign(Gtk.Align.FILL)

        centro = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )

        centro.set_valign(Gtk.Align.CENTER)
        centro.set_halign(Gtk.Align.CENTER)

        monitor = Gtk.Image.new_from_icon_name(
            "video-display-symbolic",
            Gtk.IconSize.DIALOG
        )

        centro.pack_start(monitor, False, False, 0)

        centro.pack_start(
            self.texto(
                "Monitor de gravação",
                "subtitulo"
            ),
            False, False, 0
        )

        self.cronometro = self.texto(
            "00:00:00", "cronometro"
        )

        centro.pack_start(
            self.cronometro,
            False, False, 0
        )

        preview.pack_start(centro, True, True, 0)

        principal.pack_start(preview, True, True, 0)

        # Configuracoes de video.
        grade = Gtk.Grid()
        grade.set_column_spacing(12)
        grade.set_row_spacing(10)
        grade.set_column_homogeneous(True)

        self.resolucao = Gtk.ComboBoxText()

        for item in [
            "854 x 480",
            "1280 x 720",
            "1366 x 768",
            "1920 x 1080"
        ]:
            self.resolucao.append_text(item)

        res_salva = self.config.get("resolucao", "1280 x 720")
        opcoes_res = ["854 x 480", "1280 x 720", "1366 x 768", "1920 x 1080"]
        self.resolucao.set_active(opcoes_res.index(res_salva) if res_salva in opcoes_res else 1)
        self.resolucao.connect("changed", lambda *a: self.salvar_preferencias())

        self.fps = Gtk.ComboBoxText()

        for item in ["15 FPS", "24 FPS", "30 FPS", "60 FPS"]:
            self.fps.append_text(item)

        fps_salvo = f"{int(self.config.get('fps', 30))} FPS"
        opcoes_fps = ["15 FPS", "24 FPS", "30 FPS", "60 FPS"]
        self.fps.set_active(opcoes_fps.index(fps_salvo) if fps_salvo in opcoes_fps else 2)
        self.fps.connect("changed", lambda *a: self.salvar_preferencias())

        grade.attach(
            self.painel_opcao("RESOLUÇÃO", self.resolucao),
            0, 0, 1, 1
        )

        grade.attach(
            self.painel_opcao("QUADROS POR SEGUNDO", self.fps),
            1, 0, 1, 1
        )

        # Configuracoes de audio.
        self.microfone = Gtk.Switch()
        self.microfone.set_active(bool(self.config.get("microfone", False)))
        self.microfone.connect("notify::active", lambda *a: self.salvar_preferencias())

        self.audio = Gtk.Switch()
        self.audio.set_active(bool(self.config.get("audio_sistema", False)))
        self.audio.connect("notify::active", lambda *a: self.salvar_preferencias())

        # Audio sera implementado nas proximas versoes.
        self.audio.set_sensitive(True)
        self.microfone.set_sensitive(True)

        self.audio.set_tooltip_text(
            "Capturar o som reproduzido pelo computador"
        )

        self.microfone.set_tooltip_text(
            "Capturar o som do microfone selecionado"
        )

        grade.attach(
            self.painel_audio("Microfone", self.microfone),
            0, 1, 1, 1
        )

        grade.attach(
            self.painel_audio("Áudio do sistema", self.audio),
            1, 1, 1, 1
        )

        principal.pack_start(grade, False, False, 0)

        # Botao principal.
        gravar = Gtk.Button(label="●  Iniciar gravação")
        gravar.get_style_context().add_class("gravar")
        gravar.connect("clicked", self.iniciar_gravacao)
        self.botao_gravar = gravar

        principal.pack_start(gravar, False, False, 0)

        # Acessos inferiores.
        ferramentas = Gtk.Box(spacing=10)

        pasta = Gtk.Button(label="Gravações")
        pasta.connect("clicked", self.abrir_gravacoes)

        config = Gtk.Button(label="Configurações")
        config.connect("clicked", self.abrir_configuracoes)

        sobre = Gtk.Button(label="Sobre")
        sobre.connect("clicked", self.abrir_sobre)

        for botao in [pasta, config, sobre]:
            ferramentas.pack_start(botao, True, True, 0)

        principal.pack_start(ferramentas, False, False, 0)

        principal.pack_start(Gtk.Separator(), False, False, 0)

        # Rodape e indicador de estado.
        rodape = Gtk.Box(spacing=10)

        self.status = self.texto(
            "Pronto | Tela inteira",
            "subtitulo"
        )

        rodape.pack_start(self.status, True, True, 0)

        rodape.pack_end(
            self.texto("Versão " + VERSAO, "subtitulo"),
            False, False, 0
        )

        principal.pack_start(rodape, False, False, 0)

        self.show_all()

    # Cria textos com estilo personalizado.
    def texto(self, texto, classe=""):

        label = Gtk.Label(label=texto)
        label.set_xalign(0)

        if classe:
            label.get_style_context().add_class(classe)

        return label

    # Cria paineis de configuracao.
    def painel_opcao(self, titulo, widget):

        painel = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8
        )

        painel.get_style_context().add_class("painel")

        painel.pack_start(
            self.texto(titulo, "secao"),
            False, False, 0
        )

        painel.pack_start(widget, False, False, 0)

        return painel

    def painel_audio(self, titulo, widget):

        painel = Gtk.Box(spacing=10)
        painel.get_style_context().add_class("painel")

        painel.pack_start(
            self.texto(titulo),
            True, True, 0
        )

        widget.set_valign(Gtk.Align.CENTER)

        painel.pack_end(widget, False, False, 0)

        return painel

    # Atualiza o modo selecionado.
    def alterar_modo(self, botao, modo):

        if botao.get_active() and hasattr(self, "status"):
            self.modo = modo
            self.status.set_text("Pronto | " + modo)
            self.salvar_preferencias()

    # Exibe mensagens do sistema.
    def mensagem(self, titulo, descricao):

        dialogo = Gtk.MessageDialog(
            transient_for=self,
            flags=Gtk.DialogFlags.MODAL,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=titulo
        )

        dialogo.format_secondary_text(descricao)
        dialogo.run()
        dialogo.destroy()

    # O motor de gravacao sera integrado na versao 0.2.0.
    # Bloqueia alteracoes durante a gravacao.
    def bloquear_controles(self, bloquear):

        self.resolucao.set_sensitive(not bloquear)
        self.fps.set_sensitive(not bloquear)
        self.audio.set_sensitive(not bloquear)
        self.microfone.set_sensitive(not bloquear)

        for botao in self.botoes_modo:
            botao.set_sensitive(not bloquear)

    # Inicia ou finaliza uma gravacao real.
    # Exibe as janelas disponiveis para gravacao.
    # Instala o acesso rapido na interface principal.
    # Inicializa apenas o monitoramento do controle.
    def salvar_preferencias(self):
        try:
            fps_txt = self.fps.get_active_text() if hasattr(self, "fps") else "30 FPS"
            fps_val = int(fps_txt.split()[0]) if fps_txt else 30
            salvar_config({
                "resolucao": self.resolucao.get_active_text() if hasattr(self, "resolucao") else "1280 x 720",
                "fps": fps_val,
                "audio_sistema": self.audio.get_active() if hasattr(self, "audio") else False,
                "microfone": self.microfone.get_active() if hasattr(self, "microfone") else False,
                "fonte_microfone": self.fonte_microfone,
                "volume_sistema": int(self.volume_sistema),
                "volume_microfone": int(self.volume_microfone),
                "flutuante_ativo": bool(self.flutuante_ativo),
                "modo": self.modo,
                "usar_hardware": False
            })
        except Exception:
            pass

    def preparar_flutuante(self):
        if self.flutuante_ativo and self.flutuante is None:
            self.criar_flutuante()

        GLib.timeout_add(
            500, self.atualizar_flutuante
        )

        return False

    def alternar_flutuante(self, botao):

        self.flutuante_ativo = botao.get_active()

        if self.flutuante_ativo:

            if self.flutuante is None:
                self.criar_flutuante()

            self.estado_flutuante = None
            self.atualizar_flutuante()
            if self.flutuante:
                self.flutuante.show_all()

        elif self.flutuante:
            self.flutuante.hide()

        self.salvar_preferencias()

    # Cria uma janela leve, sem bordas tradicionais.
    # Localiza o arquivo de preferencias do controle.
    def arquivo_posicao_flutuante(self):

        import os

        pasta = Path(
            os.environ.get(
                "XDG_CONFIG_HOME",
                str(Path.home() / ".config")
            )
        ) / "NextPlayRecorder"

        pasta.mkdir(parents=True, exist_ok=True)

        return pasta / "controle_flutuante.json"

    # Salva a posicao escolhida pelo usuario.
    def salvar_posicao_flutuante(self):

        import json

        if not self.flutuante:
            return

        x, y = self.flutuante.get_position()

        try:

            arquivo = self.arquivo_posicao_flutuante()

            temporario = arquivo.with_suffix(".tmp")

            temporario.write_text(
                json.dumps({"x": x, "y": y}),
                encoding="utf-8"
            )

            temporario.replace(arquivo)

        except OSError:
            pass

    # Recupera a posicao sem deixar o controle
    # desaparecer para fora do monitor.
    def restaurar_posicao_flutuante(self):

        import json
        from gi.repository import Gdk

        if not self.flutuante:
            return False

        tela = Gdk.Screen.get_default()

        largura, altura = self.flutuante.get_size()

        limite_x = max(0, tela.get_width() - largura)
        limite_y = max(0, tela.get_height() - altura)

        x = max(0, limite_x - 16)
        y = 40

        try:

            dados = json.loads(
                self.arquivo_posicao_flutuante()
                .read_text(encoding="utf-8")
            )

            x = int(dados["x"])
            y = int(dados["y"])

        except (OSError, ValueError, KeyError, TypeError):
            pass

        self.flutuante.move(
            max(0, min(x, limite_x)),
            max(0, min(y, limite_y))
        )

        return False

    # Distingue um clique de uma movimentacao (com grip de arraste).
    def pressionar_flutuante(self, widget, evento):

        if evento.button == 3:
            self.menu_flutuante(evento)
            return True

        if evento.button != 1:
            return False

        x, y = self.flutuante.get_position()

        self.arraste_flutuante = {
            "mouse_x": evento.x_root,
            "mouse_y": evento.y_root,
            "janela_x": x,
            "janela_y": y,
            "movendo": False,
            "arrastou_grip": evento.x <= 30
        }

        return True

    # Move o controle acompanhando o mouse.
    def mover_flutuante(self, widget, evento):

        from gi.repository import Gdk

        dados = getattr(
            self, "arraste_flutuante", None
        )

        if not dados:
            return False

        dx = evento.x_root - dados["mouse_x"]
        dy = evento.y_root - dados["mouse_y"]

        # Evita iniciar uma gravacao por acidente.
        if abs(dx) + abs(dy) > 5:
            dados["movendo"] = True

        if dados["movendo"]:

            tela = Gdk.Screen.get_default()

            largura, altura = (
                self.flutuante.get_size()
            )

            x = int(dados["janela_x"] + dx)
            y = int(dados["janela_y"] + dy)

            x = max(
                0, min(x, tela.get_width() - largura)
            )

            y = max(
                0, min(y, tela.get_height() - altura)
            )

            self.flutuante.move(x, y)

        return True

    # Finaliza o movimento ou executa o clique.
    def soltar_flutuante(self, widget, evento):

        if evento.button != 1:
            return False

        dados = getattr(
            self, "arraste_flutuante", None
        )

        self.arraste_flutuante = None

        if not dados:
            return True

        if dados["movendo"]:

            self.salvar_posicao_flutuante()

        else:

            self.acao_flutuante()

        return True

    # Menu profissional de acesso rapido.
    def menu_flutuante(self, evento):

        menu = Gtk.Menu()

        menu.get_style_context().add_class(
            "menu-flutuante"
        )

        def adicionar(nome, acao, habilitado=True):

            item = Gtk.MenuItem(label=nome)

            item.set_sensitive(habilitado)

            item.connect(
                "activate",
                lambda *args: acao()
            )

            menu.append(item)

        ativo = self.motor.ativo()

        adicionar(
            "Finalizar gravação"
            if ativo else "Iniciar gravação",
            self.acao_flutuante,
            not self.finalizando
        )

        adicionar(
            "Abrir gravador",
            self.present
        )

        def configuracoes():

            self.present()
            self.abrir_configuracoes(None)

        adicionar(
            "Configurações",
            configuracoes,
            not ativo and not self.finalizando
        )

        def abrir_gravacoes():

            import subprocess

            subprocess.Popen(
                ["xdg-open", str(GRAVACOES)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

        adicionar(
            "Minhas gravações",
            abrir_gravacoes
        )

        menu.append(Gtk.SeparatorMenuItem())

        def ocultar():

            self.flutuante_ativo = False
            self.flutuante.hide()

        adicionar(
            "Ocultar controle",
            ocultar
        )

        menu.show_all()
        menu.popup_at_pointer(evento)

    def criar_flutuante(self):

        from gi.repository import Gdk

        janela = Gtk.Window(
            type=Gtk.WindowType.TOPLEVEL
        )

        janela.set_title(
            "NextPlay Recorder - Controle"
        )

        # Utiliza transparencia quando o compositor permite.
        tela = janela.get_screen()
        visual = tela.get_rgba_visual()

        if visual and tela.is_composited():

            janela.set_visual(visual)
            janela.set_app_paintable(True)

            def limpar_fundo(widget, contexto):

                import cairo

                contexto.save()
                contexto.set_operator(
                    cairo.OPERATOR_SOURCE
                )

                contexto.set_source_rgba(0, 0, 0, 0)
                contexto.paint()
                contexto.restore()

                return False

            janela.connect("draw", limpar_fundo)

        janela.set_decorated(False)
        janela.set_resizable(False)
        janela.set_keep_above(True)
        janela.set_skip_taskbar_hint(True)
        janela.set_skip_pager_hint(True)
        janela.set_accept_focus(False)
        janela.stick()

        janela.get_style_context().add_class(
            "controle-flutuante"
        )

        janela.connect(
            "delete-event",
            lambda *args: True
        )

        painel = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        painel.set_border_width(0)

        self.play_flutuante = Gtk.Button()

        self.play_flutuante.set_relief(
            Gtk.ReliefStyle.NONE
        )

        self.play_flutuante.set_size_request(154, 48)

        self.play_flutuante.get_style_context().add_class(
            "play-flutuante"
        )

        self.play_flutuante.set_tooltip_text(
            "Iniciar ou finalizar gravação"
        )

        # Eventos de mouse para clique e movimento.
        self.play_flutuante.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
            | Gdk.EventMask.BUTTON1_MOTION_MASK
        )

        self.play_flutuante.connect(
            "button-press-event",
            self.pressionar_flutuante
        )

        self.play_flutuante.connect(
            "motion-notify-event",
            self.mover_flutuante
        )

        self.play_flutuante.connect(
            "button-release-event",
            self.soltar_flutuante
        )

        self.play_flutuante.set_tooltip_text(
            "Clique para gravar/parar | Arraste para mover | "
            "Botão direito para opções"
        )

        # Conecta o clique nativo como garantia adicional caso o mouse nao arraste
        def ao_entrar(w, e):
            janela_gdk = w.get_window()
            if janela_gdk:
                janela_gdk.set_cursor(
                    Gdk.Cursor.new_from_name(w.get_display(), "pointer")
                )
            return False

        self.play_flutuante.connect("enter-notify-event", ao_entrar)

        painel.pack_start(
            self.play_flutuante,
            False, False, 0
        )

        # Mantem compatibilidade com o cronometro interno.
        self.tempo_flutuante = Gtk.Label(
            label="00:00"
        )

        janela.add(painel)

        self.flutuante = janela

        self.estado_flutuante = None

        janela.show_all()

        GLib.idle_add(
            self.restaurar_posicao_flutuante
        )

    def acao_flutuante(self, *args):

        if self.finalizando:
            return

        if self.flutuante_iniciando:
            return

        if self.motor.ativo():

            self.finalizar_gravacao()
            return

        if self.modo == "Tela inteira":

            self.flutuante_iniciando = True
            self.iconify()

            # Mantem o controle visivel no mesmo lugar contando os segundos.
            GLib.timeout_add(
                250, self.iniciar_pelo_flutuante
            )

        else:

            self.present()

            self.iniciar_gravacao(
                self.botao_gravar
            )

    # Inicia somente depois de ocultar o controle.
    def iniciar_pelo_flutuante(self):

        try:

            self.iniciar_gravacao(
                self.botao_gravar
            )

        finally:

            self.flutuante_iniciando = False

        return False

    # Sincroniza a aparencia com o motor existente.

    def imagem_play_flutuante(self):
        import cairo
        from gi.repository import Gdk

        w, h = 154, 48
        superficie = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        ctx = cairo.Context(superficie)

        # Fundo em pilula escura estilo Loom / Screen Studio
        r = 22
        ctx.new_sub_path()
        ctx.arc(w - r - 2, r + 2, r, -1.5708, 0)
        ctx.arc(w - r - 2, h - r - 2, r, 0, 1.5708)
        ctx.arc(r + 2, h - r - 2, r, 1.5708, 3.1416)
        ctx.arc(r + 2, r + 2, r, 3.1416, 4.7124)
        ctx.close_path()

        ctx.set_source_rgba(0.05, 0.09, 0.16, 0.94)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.22, 0.74, 0.97, 0.55)
        ctx.set_line_width(1.2)
        ctx.stroke()

        # Grip de arraste (6 pontinhos a esquerda)
        ctx.set_source_rgba(0.58, 0.64, 0.72, 0.65)
        for dx in (16, 22):
            for dy in (18, 24, 30):
                ctx.arc(dx, dy, 1.4, 0, 6.283185)
                ctx.fill()

        # Circulo azul com icone Play
        ctx.set_source_rgb(0.15, 0.39, 0.92)
        ctx.arc(50, h / 2, 13, 0, 6.283185)
        ctx.fill()

        ctx.set_source_rgb(1, 1, 1)
        ctx.move_to(46.5, h / 2 - 5.5)
        ctx.line_to(56.5, h / 2)
        ctx.line_to(46.5, h / 2 + 5.5)
        ctx.close_path()
        ctx.fill()

        # Texto "Gravar"
        ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(12.5)
        ctx.set_source_rgb(0.95, 0.97, 1.0)
        ctx.move_to(74, h / 2 + 4.5)
        ctx.show_text("Gravar")

        superficie.flush()
        pixbuf = Gdk.pixbuf_get_from_surface(superficie, 0, 0, w, h)
        return Gtk.Image.new_from_pixbuf(pixbuf)

    def imagem_cronometro_flutuante(self, tempo):
        import cairo
        from gi.repository import Gdk

        w, h = 154, 48
        superficie = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        ctx = cairo.Context(superficie)

        # Pilula escura com borda vermelha sutil
        r = 22
        ctx.new_sub_path()
        ctx.arc(w - r - 2, r + 2, r, -1.5708, 0)
        ctx.arc(w - r - 2, h - r - 2, r, 0, 1.5708)
        ctx.arc(r + 2, h - r - 2, r, 1.5708, 3.1416)
        ctx.arc(r + 2, r + 2, r, 3.1416, 4.7124)
        ctx.close_path()

        ctx.set_source_rgba(0.05, 0.08, 0.14, 0.95)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.94, 0.27, 0.27, 0.78)
        ctx.set_line_width(1.4)
        ctx.stroke()

        # Grip de arraste
        ctx.set_source_rgba(0.58, 0.64, 0.72, 0.65)
        for dx in (16, 22):
            for dy in (18, 24, 30):
                ctx.arc(dx, dy, 1.4, 0, 6.283185)
                ctx.fill()

        # Quadrado vermelho de Stop
        ctx.set_source_rgb(0.90, 0.22, 0.22)
        ctx.arc(46, h / 2, 13, 0, 6.283185)
        ctx.fill()

        ctx.set_source_rgb(1, 1, 1)
        ctx.rectangle(41.5, h / 2 - 4.5, 9, 9)
        ctx.fill()

        # Ponto REC pulsante (alterna com segundo par/impar)
        try:
            seg = int(tempo.split(":")[-1])
        except Exception:
            seg = 0
        if seg % 2 == 0:
            ctx.set_source_rgb(0.98, 0.32, 0.32)
        else:
            ctx.set_source_rgba(0.98, 0.32, 0.32, 0.35)
        ctx.arc(70, h / 2, 3.5, 0, 6.283185)
        ctx.fill()

        # Cronometro limpo (MM:SS ou HH:MM:SS)
        partes = tempo.split(":")
        curto = f"{partes[1]}:{partes[2]}" if len(partes) == 3 and partes[0] == "00" else tempo
        ctx.select_font_face("Monospace", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(13)
        ctx.set_source_rgb(0.97, 0.98, 1.0)
        ctx.move_to(80, h / 2 + 4.8)
        ctx.show_text(curto)

        superficie.flush()
        pixbuf = Gdk.pixbuf_get_from_surface(superficie, 0, 0, w, h)
        return Gtk.Image.new_from_pixbuf(pixbuf)
    def atualizar_flutuante(self):

        if not self.flutuante:
            return True

        ativo = self.motor.ativo()

        # Mantem o controle flutuante sempre visivel no mesmo lugar.
        if not self.flutuante_ativo:

            if self.flutuante.get_visible():
                self.flutuante.hide()

            return True

        if not self.flutuante.get_visible():
            self.flutuante.show_all()

        tempo = (
            self.motor.tempo()
            if ativo else "00:00:00"
        )

        estado = (ativo, tempo)

        # Redesenha somente quando necessario.
        if self.estado_flutuante != estado:

            contexto = (
                self.play_flutuante.get_style_context()
            )

            if ativo:

                contexto.add_class("play-ativo")

                imagem = (
                    self.imagem_cronometro_flutuante(
                        tempo
                    )
                )

                self.play_flutuante.set_tooltip_text(
                    "Clique para finalizar a gravação"
                )

            else:

                contexto.remove_class("play-ativo")

                imagem = self.imagem_play_flutuante()

                self.play_flutuante.set_tooltip_text(
                    "Clique para gravar | Arraste para mover"
                )

            self.play_flutuante.set_image(imagem)
            imagem.show()

            self.estado_flutuante = estado

        self.tempo_flutuante.set_text(tempo)

        self.play_flutuante.set_sensitive(
            not self.finalizando
        )

        return True

    def selecionar_janela(self):

        from gi.repository import Pango

        dialogo = Gtk.Dialog(
            title="Selecionar janela",
            transient_for=self,
            flags=Gtk.DialogFlags.MODAL
        )

        dialogo.set_default_size(620, 480)

        dialogo.get_style_context().add_class(
            "seletor-janelas"
        )

        cancelar = dialogo.add_button(
            "Cancelar",
            Gtk.ResponseType.CANCEL
        )

        confirmar = dialogo.add_button(
            "Selecionar janela",
            Gtk.ResponseType.OK
        )

        confirmar.get_style_context().add_class(
            "botao-primario"
        )

        confirmar.set_sensitive(False)

        conteudo = dialogo.get_content_area()
        conteudo.set_border_width(20)
        conteudo.set_spacing(14)

        # Cabecalho do seletor.
        cabecalho = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=14
        )

        icone = Gtk.Image.new_from_icon_name(
            "window-new-symbolic",
            Gtk.IconSize.DIALOG
        )

        icone.get_style_context().add_class(
            "icone-janela"
        )

        cabecalho.pack_start(
            icone, False, False, 0
        )

        textos = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=4
        )

        titulo = Gtk.Label(
            label="Selecionar janela"
        )

        titulo.set_xalign(0)

        titulo.get_style_context().add_class(
            "titulo-seletor"
        )

        descricao = Gtk.Label(
            label="Escolha o aplicativo que deseja gravar."
        )

        descricao.set_xalign(0)

        descricao.get_style_context().add_class(
            "descricao-seletor"
        )

        textos.pack_start(
            titulo, False, False, 0
        )

        textos.pack_start(
            descricao, False, False, 0
        )

        cabecalho.pack_start(
            textos, True, True, 0
        )

        conteudo.pack_start(
            cabecalho, False, False, 0
        )

        # Pesquisa e atualizacao de aplicativos.
        ferramentas = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        pesquisa = Gtk.SearchEntry()

        pesquisa.set_placeholder_text(
            "Pesquisar aplicativos..."
        )

        pesquisa.get_style_context().add_class(
            "pesquisa-janelas"
        )

        atualizar = Gtk.Button()

        atualizar.set_image(
            Gtk.Image.new_from_icon_name(
                "view-refresh-symbolic",
                Gtk.IconSize.BUTTON
            )
        )

        atualizar.set_tooltip_text(
            "Atualizar lista de janelas"
        )

        ferramentas.pack_start(
            pesquisa, True, True, 0
        )

        ferramentas.pack_start(
            atualizar, False, False, 0
        )

        conteudo.pack_start(
            ferramentas, False, False, 0
        )

        # Lista de cartoes selecionaveis.
        lista = Gtk.ListBox()

        lista.set_selection_mode(
            Gtk.SelectionMode.SINGLE
        )

        lista.set_activate_on_single_click(False)

        lista.get_style_context().add_class(
            "lista-janelas"
        )

        rolagem = Gtk.ScrolledWindow()

        rolagem.set_policy(
            Gtk.PolicyType.NEVER,
            Gtk.PolicyType.AUTOMATIC
        )

        rolagem.set_min_content_height(230)
        rolagem.add(lista)

        conteudo.pack_start(
            rolagem, True, True, 0
        )

        contador = Gtk.Label()
        contador.set_xalign(0)

        contador.get_style_context().add_class(
            "descricao-seletor"
        )

        conteudo.pack_start(
            contador, False, False, 0
        )

        aviso = Gtk.Label(
            label="Mantenha a janela visível durante a gravação."
        )

        aviso.set_xalign(0)
        aviso.set_line_wrap(True)

        aviso.get_style_context().add_class(
            "descricao-seletor"
        )

        conteudo.pack_start(
            aviso, False, False, 0
        )

        # Escolhe um icone representativo.
        def obter_icone(titulo):

            nome = titulo.lower()

            if any(x in nome for x in [
                "firefox", "chrome", "chromium",
                "browser", "navegador"
            ]):
                return "web-browser-symbolic"

            if "terminal" in nome:
                return "utilities-terminal-symbolic"

            if any(x in nome for x in [
                "thunar", "arquivos", "pasta"
            ]):
                return "folder-symbolic"

            if any(x in nome for x in [
                "godot", "futcenter", "minecraft",
                "terr avium".replace(" ", "")
            ]):
                return "applications-games-symbolic"

            return "application-x-executable-symbolic"

        janelas = []

        # Atualiza o indicador de selecao.
        def selecionar(lista_widget, linha):

            confirmar.set_sensitive(
                linha is not None
            )

            for cartao in lista.get_children():

                cartao.indicador.set_from_icon_name(
                    "object-select-symbolic"
                    if cartao == linha
                    else "radio-symbolic",
                    Gtk.IconSize.BUTTON
                )

        lista.connect(
            "row-selected", selecionar
        )

        lista.connect(
            "row-activated",
            lambda *args: dialogo.response(
                Gtk.ResponseType.OK
            )
        )

        # Monta os cartoes e aplica a pesquisa.
        def mostrar(*args):

            for filho in lista.get_children():
                lista.remove(filho)

            confirmar.set_sensitive(False)

            termo = pesquisa.get_text().lower()
            quantidade = 0

            for janela in janelas:

                if termo not in janela["titulo"].lower():
                    continue

                quantidade += 1

                linha = Gtk.ListBoxRow()
                linha.janela = janela

                linha.get_style_context().add_class(
                    "cartao-janela"
                )

                painel = Gtk.Box(
                    orientation=Gtk.Orientation.HORIZONTAL,
                    spacing=14
                )

                imagem = Gtk.Image.new_from_icon_name(
                    obter_icone(janela["titulo"]),
                    Gtk.IconSize.DIALOG
                )

                imagem.get_style_context().add_class(
                    "icone-janela"
                )

                painel.pack_start(
                    imagem, False, False, 0
                )

                informacoes = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=6
                )

                nome = Gtk.Label(
                    label=janela["titulo"]
                )

                nome.set_xalign(0)
                nome.set_ellipsize(
                    Pango.EllipsizeMode.END
                )

                nome.set_tooltip_text(
                    janela["titulo"]
                )

                nome.get_style_context().add_class(
                    "nome-janela"
                )

                dimensoes = Gtk.Label(
                    label=(
                        str(janela["largura"])
                        + " × "
                        + str(janela["altura"])
                        + " pixels"
                    )
                )

                dimensoes.set_xalign(0)

                dimensoes.get_style_context().add_class(
                    "dimensoes-janela"
                )

                informacoes.pack_start(
                    nome, False, False, 0
                )

                informacoes.pack_start(
                    dimensoes, False, False, 0
                )

                painel.pack_start(
                    informacoes, True, True, 0
                )

                linha.indicador = (
                    Gtk.Image.new_from_icon_name(
                        "radio-symbolic",
                        Gtk.IconSize.BUTTON
                    )
                )

                painel.pack_end(
                    linha.indicador, False, False, 0
                )

                linha.add(painel)
                lista.add(linha)

            contador.set_text(
                f"{quantidade} janela(s) disponível(is)"
            )

            lista.show_all()

            if quantidade:
                lista.select_row(
                    lista.get_row_at_index(0)
                )

        # Consulta novamente as janelas abertas.
        def carregar(*args):

            try:

                janelas[:] = CapturaJanelas.listar()

                aviso.set_text(
                    "Mantenha a janela visível durante a gravação."
                )

            except Exception as erro:

                janelas.clear()
                aviso.set_text(str(erro))

            mostrar()

        pesquisa.connect(
            "search-changed", mostrar
        )

        atualizar.connect(
            "clicked", carregar
        )

        carregar()

        dialogo.show_all()

        resposta = dialogo.run()

        resultado = None

        if resposta == Gtk.ResponseType.OK:

            linha = lista.get_selected_row()

            if linha is not None:
                resultado = linha.janela

        dialogo.destroy()

        return resultado

    def iniciar_gravacao(self, botao):

        if self.finalizando:
            return

        if self.motor.ativo():
            self.finalizar_gravacao()
            return

        self.janela_selecionada = None
        self.regiao_selecionada = None

        if self.modo == "Região":
            self.iconify()
            while Gtk.events_pending():
                Gtk.main_iteration()
            time.sleep(0.2)
            self.regiao_selecionada = escolher_regiao()
            if not self.regiao_selecionada:
                self.present()
                return

        if self.modo == "Janela":

            self.janela_selecionada = (
                self.selecionar_janela()
            )

            if not self.janela_selecionada:
                return

            try:

                CapturaJanelas.ativar(
                    self.janela_selecionada["id"]
                )

            except Exception as erro:

                self.mensagem(
                    "Erro ao selecionar janela",
                    str(erro)
                )

                return

        resolucao = self.resolucao.get_active_text()
        fps = int(self.fps.get_active_text().split()[0])

        try:

            self.motor.iniciar(
                GRAVACOES,
                resolucao,
                fps,
                self.audio.get_active(),
                self.microfone.get_active(),
                self.fonte_microfone,
                self.volume_sistema,
                self.volume_microfone,
                janela=(
                    self.janela_selecionada["id"]
                    if self.janela_selecionada
                    else None
                ),
                regiao=self.regiao_selecionada
            )

        except Exception as erro:

            self.mensagem("Erro de gravação", str(erro))
            return

        self.bloquear_controles(True)
        self.botao_gravar.get_style_context().add_class(
            "gravando"
        )

        self.botao_gravar.set_label(
            "■  Finalizar gravação"
        )

        self.status.set_text(
            "Gravando | " + resolucao
            + " | " + str(fps) + " FPS"
        )

        self.cronometro.set_text("00:00:00")

        # Atualiza a interface sem bloquear o GTK.
        if self.janela_selecionada:

            self.status.set_text(
                "Gravando janela | "
                + self.janela_selecionada["titulo"][:45]
            )

        GLib.timeout_add(250, self.monitorar_gravacao)

    # Solicita a finalizacao do arquivo.
    def finalizar_gravacao(self):

        if self.finalizando:
            return

        self.finalizando = True
        self.limite_finalizacao = time.monotonic() + 30

        self.botao_gravar.set_sensitive(False)
        self.botao_gravar.set_label("Finalizando...")

        self.status.set_text("Salvando vídeo...")

        self.motor.parar()

    # Monitora tempo, espaco e encerramento do FFmpeg.
    def monitorar_gravacao(self):

        if self.motor.ativo():

            if self.finalizando:

                # Evita esperar indefinidamente.
                if time.monotonic() > self.limite_finalizacao:

                    self.motor.processo.kill()

                return True

            self.cronometro.set_text(self.motor.tempo())

            if shutil.disk_usage(GRAVACOES).free < 512 * 1024**2:

                self.finalizar_gravacao()

            return True

        resultado = self.motor.resultado()
        arquivo = self.motor.arquivo
        log = self.motor.caminho_log

        self.motor.limpar()

        self.finalizando = False
        self.bloquear_controles(False)
        self.botao_gravar.get_style_context().remove_class(
            "gravando"
        )

        self.botao_gravar.set_sensitive(True)
        self.botao_gravar.set_label("●  Iniciar gravação")

        self.status.set_text("Pronto | " + self.modo)

        if resultado == 0 and arquivo and arquivo.exists() and arquivo.stat().st_size > 0:

            tamanho = arquivo.stat().st_size / (1024 * 1024)

            self.mensagem(
                "Gravação concluída",
                str(arquivo) + "\n\n"
                + f"Tamanho: {tamanho:.2f} MB"
            )

        else:

            self.mensagem(
                "Falha na gravação",
                "Consulte o arquivo de diagnóstico:\n"
                + str(log)
            )

        return False

    # Protege o arquivo ao fechar a janela.
    def ao_fechar(self, janela, evento):

        if self.finalizando:
            return True

        if self.motor.ativo():

            self.finalizar_gravacao()

            return True

        return False

    # Abre a pasta real de gravacoes.
    def abrir_gravacoes(self, botao):

        subprocess.Popen(["xdg-open", str(GRAVACOES)])

    # Configuracoes modernas com sidebar, cards e badges dinamicos (v0.7.1).
    def abrir_configuracoes(self, botao):

        if self.motor.processo is not None:
            self.mensagem(
                "Gravação em andamento",
                "Finalize a gravação antes de alterar as configurações."
            )
            return

        dialogo = Gtk.Window(
            title="Configurações — NextPlay Recorder",
            transient_for=self,
            modal=True
        )
        dialogo.set_default_size(740, 520)
        dialogo.set_resizable(False)
        dialogo.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        dialogo.get_style_context().add_class("config-dialog")

        raiz = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        dialogo.add(raiz)

        # ---- Cabecalho ----
        cab = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        cab.get_style_context().add_class("config-header-card")

        icone_cab = Gtk.Image.new_from_icon_name(
            "preferences-system-symbolic", Gtk.IconSize.DIALOG
        )
        icone_cab.set_pixel_size(34)
        cab.pack_start(icone_cab, False, False, 0)

        box_tit = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        lbl_t = Gtk.Label(label="Configurações")
        lbl_t.set_xalign(0)
        lbl_t.get_style_context().add_class("titulo-config-premium")
        lbl_s = Gtk.Label(label="Personalize áudio, vídeo e controles do NextPlay Recorder")
        lbl_s.set_xalign(0)
        lbl_s.get_style_context().add_class("subtitulo-config-premium")
        box_tit.pack_start(lbl_t, False, False, 0)
        box_tit.pack_start(lbl_s, False, False, 0)
        cab.pack_start(box_tit, True, True, 0)

        badge_ver = Gtk.Label(label=f"v{VERSAO}")
        badge_ver.set_valign(Gtk.Align.CENTER)
        badge_ver.get_style_context().add_class("config-value-badge")
        cab.pack_end(badge_ver, False, False, 0)

        raiz.pack_start(cab, False, False, 0)

        # ---- Corpo: Sidebar + Stack ----
        corpo = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        raiz.pack_start(corpo, True, True, 0)

        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        sidebar.set_size_request(195, -1)
        sidebar.get_style_context().add_class("config-sidebar")
        corpo.pack_start(sidebar, False, False, 0)

        stack = Gtk.Stack()
        stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        stack.set_transition_duration(140)

        rolagem = Gtk.ScrolledWindow()
        rolagem.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        rolagem.add(stack)
        corpo.pack_start(rolagem, True, True, 0)

        def criar_card(titulo, descricao, widget_dir=None, icone_nome=None):
            card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
            card.get_style_context().add_class("config-card")

            if icone_nome:
                ico = Gtk.Image.new_from_icon_name(icone_nome, Gtk.IconSize.LARGE_TOOLBAR)
                ico.set_valign(Gtk.Align.CENTER)
                card.pack_start(ico, False, False, 0)

            txts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            t = Gtk.Label(label=titulo)
            t.set_xalign(0)
            t.get_style_context().add_class("config-card-title")
            d = Gtk.Label(label=descricao)
            d.set_xalign(0)
            d.set_line_wrap(True)
            d.get_style_context().add_class("config-card-desc")
            txts.pack_start(t, False, False, 0)
            txts.pack_start(d, False, False, 0)
            card.pack_start(txts, True, True, 0)

            if widget_dir is not None:
                widget_dir.set_valign(Gtk.Align.CENTER)
                card.pack_end(widget_dir, False, False, 0)

            return card

        def secao(texto):
            lbl = Gtk.Label(label=texto.upper())
            lbl.set_xalign(0)
            lbl.get_style_context().add_class("config-section-title")
            return lbl

        # ==== ABA 1: GERAL ====
        pg_geral = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        pg_geral.set_border_width(22)
        pg_geral.pack_start(secao("Interface e controles"), False, False, 0)

        sw_flut = Gtk.Switch()
        sw_flut.set_active(self.flutuante_ativo)
        sw_flut.connect("notify::active", lambda w, p: self.alternar_flutuante(w))
        pg_geral.pack_start(
            criar_card(
                "Barra flutuante de gravação",
                "Mantém o botão gravar/parar e o cronômetro visíveis sobre a tela. "
                "Desative para gravar tela inteira 100% limpa.",
                sw_flut,
                "window-new-symbolic"
            ),
            False, False, 0
        )

        pg_geral.pack_start(secao("Armazenamento"), False, False, 0)
        btn_abrir_pasta = Gtk.Button(label="Abrir pasta")
        btn_abrir_pasta.get_style_context().add_class("config-btn-ghost")
        btn_abrir_pasta.connect("clicked", self.abrir_gravacoes)
        pg_geral.pack_start(
            criar_card(
                "Pasta de gravações",
                str(GRAVACOES),
                btn_abrir_pasta,
                "folder-videos-symbolic"
            ),
            False, False, 0
        )

        stack.add_named(pg_geral, "geral")

        # ==== ABA 2: AUDIO ====
        pg_audio = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        pg_audio.set_border_width(22)
        pg_audio.pack_start(secao("Entrada de microfone"), False, False, 0)

        dispositivos = Gtk.ComboBoxText()
        dispositivos.append("padrao", "Microfone padrão do sistema")
        try:
            for fonte in self.motor.listar_microfones():
                nome = fonte.replace("alsa_input.", "").replace("_", " ")
                dispositivos.append(fonte, nome)
        except Exception:
            pass
        dispositivos.set_active_id(self.fonte_microfone or "padrao")
        if dispositivos.get_active() < 0:
            dispositivos.set_active(0)

        card_mic_sel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card_mic_sel.get_style_context().add_class("config-card")
        lbl_ms = Gtk.Label(label="Dispositivo de microfone")
        lbl_ms.set_xalign(0)
        lbl_ms.get_style_context().add_class("config-card-title")
        card_mic_sel.pack_start(lbl_ms, False, False, 0)
        card_mic_sel.pack_start(dispositivos, False, False, 0)
        pg_audio.pack_start(card_mic_sel, False, False, 0)

        pg_audio.pack_start(secao("Níveis de volume (somente na gravação)"), False, False, 0)

        def criar_card_volume(titulo, desc, valor_inicial):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            card.get_style_context().add_class("config-card")
            topo = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            t = Gtk.Label(label=titulo)
            t.set_xalign(0)
            t.get_style_context().add_class("config-card-title")
            badge = Gtk.Label(label=f"{int(valor_inicial)}%")
            badge.get_style_context().add_class("config-value-badge")
            topo.pack_start(t, True, True, 0)
            topo.pack_end(badge, False, False, 0)
            d = Gtk.Label(label=desc)
            d.set_xalign(0)
            d.get_style_context().add_class("config-card-desc")
            escala = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5)
            escala.set_draw_value(False)
            escala.set_value(valor_inicial)
            escala.connect("value-changed", lambda s: badge.set_text(f"{int(s.get_value())}%"))
            card.pack_start(topo, False, False, 0)
            card.pack_start(d, False, False, 0)
            card.pack_start(escala, False, False, 0)
            return card, escala

        card_vs, escala_sis = criar_card_volume(
            "Áudio do sistema",
            "Volume do som capturado do computador (jogos, navegador, apps).",
            self.volume_sistema
        )
        pg_audio.pack_start(card_vs, False, False, 0)

        card_vm, escala_mic = criar_card_volume(
            "Microfone",
            "Ganho da sua voz na gravação final.",
            self.volume_microfone
        )
        pg_audio.pack_start(card_vm, False, False, 0)

        stack.add_named(pg_audio, "audio")

        # ==== ABA 3: SOBRE ====
        pg_sobre = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        pg_sobre.set_border_width(22)
        pg_sobre.pack_start(secao("Informações do aplicativo"), False, False, 0)

        pg_sobre.pack_start(
            criar_card(
                "NextPlay Recorder",
                f"Versão {VERSAO} • Desenvolvido por Fernando Mendes (NextPlay Studios). "
                "Gravador de tela leve e moderno para Linux.",
                None,
                "video-display-symbolic"
            ),
            False, False, 0
        )

        pg_sobre.pack_start(
            criar_card(
                "Tecnologia",
                "Interface GTK 3 • Motor FFmpeg (x11grab / PulseAudio) • Salvo em MP4 com faststart.",
                None,
                "emblem-system-symbolic"
            ),
            False, False, 0
        )

        stack.add_named(pg_sobre, "sobre")

        # ---- Botoes da sidebar ----
        primeiro_nav = None
        for nome_aba, id_aba, icone_aba in [
            ("Geral", "geral", "preferences-system-symbolic"),
            ("Áudio", "audio", "audio-headphones-symbolic"),
            ("Sobre", "sobre", "help-about-symbolic"),
        ]:
            btn_nav = Gtk.RadioButton.new_from_widget(primeiro_nav)
            btn_nav.set_mode(False)
            btn_nav.get_style_context().add_class("config-nav-btn")

            box_nav = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            box_nav.pack_start(
                Gtk.Image.new_from_icon_name(icone_aba, Gtk.IconSize.BUTTON),
                False, False, 0
            )
            lbl_nav = Gtk.Label(label=nome_aba)
            lbl_nav.set_xalign(0)
            box_nav.pack_start(lbl_nav, True, True, 0)
            btn_nav.add(box_nav)

            def ao_trocar(b, target=id_aba):
                if b.get_active():
                    stack.set_visible_child_name(target)

            btn_nav.connect("toggled", ao_trocar)
            if primeiro_nav is None:
                primeiro_nav = btn_nav
                btn_nav.set_active(True)
            sidebar.pack_start(btn_nav, False, False, 0)

        # ---- Rodape com botoes ----
        rodape = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        rodape.get_style_context().add_class("config-footer")

        btn_cancelar = Gtk.Button(label="Cancelar")
        btn_cancelar.get_style_context().add_class("config-btn-ghost")
        btn_cancelar.connect("clicked", lambda *a: dialogo.destroy())

        btn_aplicar = Gtk.Button(label="Salvar alterações")
        btn_aplicar.get_style_context().add_class("config-btn-save")

        def aplicar_e_fechar(*args):
            fonte = dispositivos.get_active_id()
            self.fonte_microfone = None if fonte == "padrao" else fonte
            self.volume_sistema = int(escala_sis.get_value())
            self.volume_microfone = int(escala_mic.get_value())
            self.salvar_preferencias()
            dialogo.destroy()

        btn_aplicar.connect("clicked", aplicar_e_fechar)

        rodape.pack_end(btn_aplicar, False, False, 0)
        rodape.pack_end(btn_cancelar, False, False, 0)
        raiz.pack_end(rodape, False, False, 0)

        dialogo.show_all()

    def abrir_sobre(self, botao):

        dialogo = Gtk.AboutDialog(transient_for=self)

        dialogo.set_program_name("NextPlay Recorder")
        dialogo.set_version(VERSAO)
        dialogo.set_authors(["Fernando Mendes"])
        dialogo.set_copyright("© 2026 NextPlay Studios")

        dialogo.set_comments(
            "Gravador de tela desenvolvido para Linux.\n"
            "Leve, moderno e independente."
        )

        dialogo.run()
        dialogo.destroy()


# Inicializacao do programa.
if __name__ == "__main__":
    Recorder()
    Gtk.main()
