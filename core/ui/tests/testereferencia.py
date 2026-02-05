from tkinter.font import names

import dearpygui.dearpygui as dpg
from ctypes import windll
import ctypes
import threading
from ctypes import wintypes

from core.winapi import list_processes


def run_ui():

    dpg.create_context()


    with dpg.window(label='',autosize=True,width=400, height=400, no_collapse=True, no_move=True, tag='main_window' ):
        with dpg.menu_bar():
            with dpg.menu(label='Arquivo'):

                dpg.add_menu_item(label='Executar nova tarefa',)
                dpg.add_menu_item(label='Sair', callback=dpg.stop_dearpygui)
            with dpg.menu(label='Opções'):
                pass
            with dpg.menu(label='Exibir'):
                dpg.add_menu_item(label='DEBUG - clear', callback=lambda: clear_table())
                dpg.add_menu_item(label='DEBUG - refresh', callback=lambda: refresh_table())
                pass
        with dpg.tab_bar():
            with dpg.tab(label="Processos"):
                with dpg.table(
                        header_row=False,  # Sem cabeçalho
                        resizable=True,
                        policy=dpg.mvTable_SizingStretchProp,
                        tag='totals_table',
                        scrollY=False,
                ):
                    # Mesmas colunas da tabela principal
                    dpg.add_table_column(label="", width_stretch=False, width_fixed=False, init_width_or_weight=1)
                    dpg.add_table_column(label="", width_fixed=True)
                    dpg.add_table_column(label="", width_fixed=True)
                    dpg.add_table_column(label="", width_fixed=True)
                    dpg.add_table_column(label="", width_fixed=True)
                    dpg.add_table_column(label="", width_fixed=True)
                    dpg.add_table_column(label="", width_fixed=True)

                    # Uma única linha com os totais
                    with dpg.table_row():
                        dpg.add_text("")  # Nome (vazio)
                        dpg.add_text("")  # Status (vazio)
                        dpg.add_text("27%", tag="cpu_total")
                        dpg.add_text("71%", tag="mem_total")
                        dpg.add_text("0%", tag="disk_total")
                        dpg.add_text("0%", tag="gpu_total")
                        dpg.add_text("")  # Mecanismo GPU (vazio)

                with dpg.table(
                        header_row=True,
                        resizable=True,
                        sortable=True,
                        reorderable=True,
                        hideable=True,
                        row_background=True,
                        borders_innerH=True,
                        borders_outerH=True,
                        borders_innerV=True,
                        borders_outerV=True,
                        scrollY=True,
                        policy=dpg.mvTable_SizingStretchProp,
                        tag='process_table',

                ):


                    dpg.add_table_column(label="Nome",width_stretch=False,width_fixed=False,init_width_or_weight=1)
                    dpg.add_table_column(label="Status",width_fixed=True)
                    dpg.add_table_column(label="CPU",width_fixed=True)
                    dpg.add_table_column(label="Memória",width_fixed=True)
                    dpg.add_table_column(label="Disco",width_fixed=True)
                    dpg.add_table_column(label="GPU",width_fixed=True)
                    dpg.add_table_column(label="Mecanismo de GPU",width_fixed=True)




                    def clear_table():
                        children = dpg.get_item_children("process_table", 1)
                        if children:
                            for row in children:
                                dpg.delete_item(row)

                    def add_process(nome='?', status="?", cpu='?', mem="?", disk="?", gpu='?', engine='?'):
                        with dpg.table_row(parent='process_table'):
                            dpg.add_text(nome)
                            with dpg.popup(parent=dpg.last_item(),no_move=True):
                                dpg.add_text("A popup")
                            dpg.add_text(status)
                            with dpg.popup(parent=dpg.last_item(),no_move=True):
                                dpg.add_text("A popup")
                            dpg.add_text(f"{cpu}%")
                            with dpg.popup(parent=dpg.last_item(),no_move=True):
                                dpg.add_text("A popup")
                            dpg.add_text(mem)
                            with dpg.popup(parent=dpg.last_item(), no_move=True):
                                pass
                            dpg.add_text(disk)
                            with dpg.popup(parent=dpg.last_item(), no_move=True):
                                pass
                            dpg.add_text(f"{gpu}%")
                            with dpg.popup(parent=dpg.last_item(), no_move=True):
                                pass
                            dpg.add_text(engine)
                            with dpg.popup(parent=dpg.last_item(),no_move=True):
                                dpg.add_text("A popup")




                    def refresh_table():
                        clear_table()

                        processes = list_processes()

                        for p in processes:
                            add_process(nome=p.name)


                    #add_process("aaaa", "", 0.0, "3260,7 MB", "0 MB/s", 0, "")
                    #add_process("Brave Browser (21)", "", 0.0, "2545,3 MB", "0 MB/s", 0, "GPU 1 - 3D")
                    #add_process("Gerenciador de Tarefas", "", 3.0, "37,0 MB", "1,3 MB/s", 0, "")

            with dpg.tab(label="Desempenho"):
                dpg.add_text("Gráficos de CPU / RAM / GPU")

            with dpg.tab(label="Histórico de aplicativos"):
                dpg.add_text("Histórico")

            with dpg.tab(label="Inicializar"):
                dpg.add_text("Programas na inicialização")

            with dpg.tab(label="Usuários"):
                dpg.add_text("Usuários logados")

            with dpg.tab(label="Detalhes"):
                dpg.add_text("Detalhes dos processos")

            with dpg.tab(label="Serviços"):
                dpg.add_text("Serviços do Windows")

    dpg.create_viewport(title='TaskManagerApp', width=800,height=200,min_width=500)
    dpg.setup_dearpygui()
    dpg.show_viewport()


    hwnd = windll.user32.GetActiveWindow()
    dwmapi = ctypes.WinDLL('dwmapi', use_last_error=True)


    def flash_window_trick(hwnd):
        """Usa flash da janela para triggerar redesenho"""
        user32 = ctypes.WinDLL('user32', use_last_error=True)

        # Flash rápido (1 ciclo)
        FLASHW_ALL = 0x00000003

        class FLASHWINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.UINT),
                ("hwnd", wintypes.HWND),
                ("dwFlags", wintypes.DWORD),
                ("uCount", wintypes.UINT),
                ("dwTimeout", wintypes.DWORD)
            ]

        flash_info = FLASHWINFO()
        flash_info.cbSize = ctypes.sizeof(FLASHWINFO)
        flash_info.hwnd = hwnd
        flash_info.dwFlags = FLASHW_ALL
        flash_info.uCount = 1  # Apenas 1 flash
        flash_info.dwTimeout = 0  # Usa default

        user32.FlashWindowEx(ctypes.byref(flash_info))

    def aplicarDarkTitle():
        for i in range(1):
            try:
                # Dark mode imersivo (Windows 10/11)
                DWMWA_USE_IMMERSIVE_DARK_MODE = 20
                value = ctypes.c_int(1)
                result = dwmapi.DwmSetWindowAttribute(
                    hwnd,
                    DWMWA_USE_IMMERSIVE_DARK_MODE,
                    ctypes.byref(value),
                    ctypes.sizeof(value))
                flash_window_trick(hwnd)
            except Exception as e:
                print(f"Erro: {e}")



    thread = threading.Thread(target=aplicarDarkTitle, daemon=True)
    thread.start()


    #dpg.set_render_callback(tick)

    dpg.set_primary_window("main_window", value=True)
    #refresh_table()
    dpg.start_dearpygui()

    dpg.destroy_context()
