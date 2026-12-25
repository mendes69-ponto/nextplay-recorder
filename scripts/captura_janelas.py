import ctypes
import os
import re
import subprocess


def _x11_lib():
    for nome in ("libX11.so.6", "libX11.so"):
        try:
            x11 = ctypes.CDLL(nome)
            # Assinaturas 64-bit obrigatórias para não truncar ponteiros Display*
            x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            x11.XOpenDisplay.restype = ctypes.c_void_p
            x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
            x11.XCloseDisplay.restype = ctypes.c_int
            x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
            x11.XDefaultRootWindow.restype = ctypes.c_ulong
            x11.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
            x11.XInternAtom.restype = ctypes.c_ulong
            x11.XGetWindowProperty.argtypes = [
                ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
                ctypes.c_long, ctypes.c_long, ctypes.c_int, ctypes.c_ulong,
                ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_int),
                ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong),
                ctypes.POINTER(ctypes.c_void_p),
            ]
            x11.XGetWindowProperty.restype = ctypes.c_int
            x11.XFree.argtypes = [ctypes.c_void_p]
            x11.XFree.restype = ctypes.c_int
            x11.XGetWindowAttributes.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p]
            x11.XGetWindowAttributes.restype = ctypes.c_int
            x11.XSendEvent.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_long, ctypes.c_void_p]
            x11.XSendEvent.restype = ctypes.c_int
            x11.XFlush.argtypes = [ctypes.c_void_p]
            x11.XFlush.restype = ctypes.c_int
            return x11
        except OSError:
            continue
    return None


class _XWindowAttributes(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_int),
        ("y", ctypes.c_int),
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("border_width", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("visual", ctypes.c_void_p),
        ("root", ctypes.c_ulong),
        ("class_", ctypes.c_int),
        ("bit_gravity", ctypes.c_int),
        ("win_gravity", ctypes.c_int),
        ("backing_store", ctypes.c_int),
        ("backing_planes", ctypes.c_ulong),
        ("backing_pixel", ctypes.c_ulong),
        ("save_under", ctypes.c_int),
        ("colormap", ctypes.c_ulong),
        ("map_installed", ctypes.c_int),
        ("map_state", ctypes.c_int),
        ("all_event_masks", ctypes.c_long),
        ("your_event_mask", ctypes.c_long),
        ("do_not_propagate_mask", ctypes.c_long),
        ("override_redirect", ctypes.c_int),
        ("screen", ctypes.c_void_p),
    ]


class _XClientMessageEvent(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_int),
        ("serial", ctypes.c_ulong),
        ("send_event", ctypes.c_int),
        ("display", ctypes.c_void_p),
        ("window", ctypes.c_ulong),
        ("message_type", ctypes.c_ulong),
        ("format", ctypes.c_int),
        ("data", ctypes.c_long * 5),
    ]


def _get_prop_ulong_array(x11, dpy, win, atom_name):
    atom = x11.XInternAtom(dpy, atom_name.encode(), False)
    actual_type = ctypes.c_ulong()
    actual_format = ctypes.c_int()
    nitems = ctypes.c_ulong()
    bytes_after = ctypes.c_ulong()
    prop = ctypes.c_void_p()

    status = x11.XGetWindowProperty(
        dpy, win, atom, 0, 4096, False, 0,
        ctypes.byref(actual_type), ctypes.byref(actual_format),
        ctypes.byref(nitems), ctypes.byref(bytes_after),
        ctypes.byref(prop)
    )
    if status != 0 or not prop.value or nitems.value == 0:
        if prop.value:
            x11.XFree(prop)
        return []

    arr = ctypes.cast(prop.value, ctypes.POINTER(ctypes.c_ulong))
    vals = [int(arr[i]) for i in range(nitems.value)]
    x11.XFree(prop)
    return vals


def _get_window_title(x11, dpy, win):
    for atom_name in ("_NET_WM_NAME", "WM_NAME"):
        atom = x11.XInternAtom(dpy, atom_name.encode(), False)
        actual_type = ctypes.c_ulong()
        actual_format = ctypes.c_int()
        nitems = ctypes.c_ulong()
        bytes_after = ctypes.c_ulong()
        prop = ctypes.c_void_p()

        status = x11.XGetWindowProperty(
            dpy, win, atom, 0, 1024, False, 0,
            ctypes.byref(actual_type), ctypes.byref(actual_format),
            ctypes.byref(nitems), ctypes.byref(bytes_after),
            ctypes.byref(prop)
        )
        if status == 0 and prop.value and nitems.value > 0:
            raw = ctypes.string_at(prop.value, nitems.value)
            x11.XFree(prop)
            texto = raw.decode("utf-8", errors="ignore").strip("\x00 ").strip()
            if texto:
                return texto
        if prop.value:
            x11.XFree(prop)
    return ""


class CapturaJanelas:

    @staticmethod
    def listar():
        try:
            resultado = subprocess.check_output(
                ["wmctrl", "-lG"],
                text=True,
                timeout=5
            )
            janelas = []
            for linha in resultado.splitlines():
                campos = linha.split(maxsplit=7)
                if len(campos) < 8:
                    continue
                identificador = campos[0]
                area = campos[1]
                titulo = campos[7]
                if area == "-1" or "nextplay recorder" in titulo.lower():
                    continue
                try:
                    largura = int(campos[4])
                    altura = int(campos[5])
                except ValueError:
                    continue
                if largura < 100 or altura < 100:
                    continue
                largura -= largura % 2
                altura -= altura % 2
                janelas.append({
                    "id": identificador,
                    "titulo": titulo,
                    "largura": largura,
                    "altura": altura
                })
            return sorted(janelas, key=lambda janela: janela["titulo"].lower())
        except FileNotFoundError:
            pass

        x11 = _x11_lib()
        if not x11:
            return []

        dpy = x11.XOpenDisplay(None)
        if not dpy:
            return []

        try:
            root = x11.XDefaultRootWindow(dpy)
            wids = _get_prop_ulong_array(x11, dpy, root, "_NET_CLIENT_LIST")
            janelas = []

            for wid in wids:
                titulo = _get_window_title(x11, dpy, wid)
                if not titulo or "nextplay recorder" in titulo.lower():
                    continue

                desktop = _get_prop_ulong_array(x11, dpy, wid, "_NET_WM_DESKTOP")
                if desktop and desktop[0] in (0xFFFFFFFF, -1):
                    continue

                attr = _XWindowAttributes()
                if not x11.XGetWindowAttributes(dpy, wid, ctypes.byref(attr)):
                    continue

                largura = int(attr.width)
                altura = int(attr.height)
                if largura < 100 or altura < 100:
                    continue

                largura -= largura % 2
                altura -= altura % 2

                janelas.append({
                    "id": f"0x{wid:08x}",
                    "titulo": titulo,
                    "largura": largura,
                    "altura": altura
                })

            return sorted(janelas, key=lambda janela: janela["titulo"].lower())
        finally:
            x11.XCloseDisplay(dpy)

    @staticmethod
    def dimensoes(identificador):
        try:
            resultado = subprocess.check_output(
                ["xwininfo", "-id", identificador],
                text=True,
                timeout=5,
                env={**os.environ, "LC_ALL": "C"}
            )
            largura = re.search(r"Width:\s+(\d+)", resultado)
            altura = re.search(r"Height:\s+(\d+)", resultado)
            if not largura or not altura:
                raise RuntimeError("Não foi possível identificar a janela.")
            if "Map State: IsViewable" not in resultado:
                raise RuntimeError("A janela precisa estar aberta e visível.")
            w = int(largura.group(1))
            h = int(altura.group(1))
            w -= w % 2
            h -= h % 2
            if w < 2 or h < 2:
                raise RuntimeError("Dimensões da janela inválidas para gravação.")
            return w, h
        except FileNotFoundError:
            pass

        x11 = _x11_lib()
        if not x11:
            raise RuntimeError("Biblioteca X11 indisponível para consultar a janela.")

        dpy = x11.XOpenDisplay(None)
        if not dpy:
            raise RuntimeError("Não foi possível conectar ao servidor X11.")

        try:
            wid = int(identificador, 16) if isinstance(identificador, str) and identificador.startswith("0x") else int(identificador)
            attr = _XWindowAttributes()
            if not x11.XGetWindowAttributes(dpy, wid, ctypes.byref(attr)):
                raise RuntimeError("Não foi possível identificar a janela.")
            if attr.map_state != 2:
                raise RuntimeError("A janela precisa estar aberta e visível.")
            w = int(attr.width) - (int(attr.width) % 2)
            h = int(attr.height) - (int(attr.height) % 2)
            if w < 2 or h < 2:
                raise RuntimeError("Dimensões da janela inválidas para gravação.")
            return w, h
        finally:
            x11.XCloseDisplay(dpy)

    @staticmethod
    def ativar(identificador):
        try:
            subprocess.run(
                ["wmctrl", "-ia", identificador],
                check=True,
                timeout=5
            )
            return
        except FileNotFoundError:
            pass

        x11 = _x11_lib()
        if not x11:
            return

        dpy = x11.XOpenDisplay(None)
        if not dpy:
            return

        try:
            root = x11.XDefaultRootWindow(dpy)
            wid = int(identificador, 16) if isinstance(identificador, str) and identificador.startswith("0x") else int(identificador)
            atom = x11.XInternAtom(dpy, b"_NET_ACTIVE_WINDOW", False)

            ev = _XClientMessageEvent()
            ev.type = 33
            ev.window = wid
            ev.message_type = atom
            ev.format = 32
            ev.data[0] = 2
            ev.data[1] = 0
            ev.data[2] = 0

            mask = (1 << 20) | (1 << 19)
            x11.XSendEvent(dpy, root, False, mask, ctypes.byref(ev))
            x11.XFlush(dpy)
        finally:
            x11.XCloseDisplay(dpy)
