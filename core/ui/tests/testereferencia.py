import dearpygui.dearpygui as dpg
from ctypes import windll
import ctypes
import threading
from ctypes import wintypes

from core.winapi import list_processes


def run_ui():

    dpg.create_context()

    texture_data = []
    # !!! RGB !!!
    for i in range(0, 100 * 100):
        texture_data.append(37 / 255)
        texture_data.append(37 /255)
        texture_data.append(37 / 255)
        texture_data.append(255 / 255)

    with dpg.texture_registry(show=False):
        dpg.add_static_texture(width=100, height=100, default_value=texture_data, tag="texture_tag", )


    with dpg.window(label='',autosize=True,width=400, height=400, no_collapse=True, no_move=True, tag='main_window'):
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

                # Remove things from table
                with dpg.theme() as Ptable_theme:
                    with dpg.theme_component(dpg.mvTable):
                        dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, (255, 0, 0, 0), category=dpg.mvThemeCat_Core)
                        dpg.add_theme_color(dpg.mvThemeCol_HeaderActive, (0, 0, 0, 0), category=dpg.mvThemeCat_Core)
                        dpg.add_theme_color(dpg.mvThemeCol_Header, (0, 0, 0, 0), category=dpg.mvThemeCat_Core)
                        dpg.add_theme_color(dpg.mvThemeCol_TableHeaderBg, (0, 0, 0, 0), category=dpg.mvThemeCat_Core)
                        dpg.add_theme_color(dpg.mvThemeCol_PopupBg, (0, 0, 0, 1))
                        dpg.add_theme_style(dpg.mvStyleVar_WindowMinSize, 0, 0)
                        dpg.add_theme_style(dpg.mvStyleVar_PopupBorderSize, 0, 0)
                        dpg.add_theme_color(dpg.mvStyleVar_PopupRounding, (0, 0, 0, 0))
                        dpg.add_theme_color(dpg.mvThemeCol_ScrollbarBg, (0, 0, 0, 0))
                        dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrab, (0, 0, 0, 0))
                        dpg.add_theme_color(dpg.mvThemeCol_TableBorderStrong, (0, 0, 0, 0))

                # Table Total Porcent
                with dpg.table(
                        header_row=True,
                        resizable=False,
                        sortable=True,
                        reorderable=True,
                        hideable=False,
                        row_background=True,
                        borders_innerH=False,
                        borders_outerH=False,
                        borders_innerV=True,#
                        borders_outerV=True,#
                        scrollY=True,
                        policy=dpg.mvTable_SizingStretchProp,
                        height=40,
                        freeze_rows=2,
                        tag='Ptable') as Ptable:

                    dpg.add_table_column(label="    ",width_stretch=False,width_fixed=False,init_width_or_weight=1)
                    dpg.add_table_column(label="      ",width_fixed=True)
                    dpg.add_table_column(label="   ",width_fixed=True)
                    dpg.add_table_column(label="       ",width_fixed=True)
                    dpg.add_table_column(label="     ",width_fixed=True)
                    dpg.add_table_column(label="   ",width_fixed=True)
                    dpg.add_table_column(label="                ",width_fixed=True)

                    with dpg.font_registry():
                        # Carregando a Arial do Windows em dois tamanhos
                        try:
                            try:
                                font_normal = dpg.add_font("core/ui/assets/fonts/Minecraft.ttf", 16)
                            except:
                                print('error loading font, trying other')
                            finally:
                                font_normal = dpg.add_font("../assets/fonts/Minecraft.ttf", 16)
                                print('success loading other!')
                        except:
                            print('error loading font')

                    # Uma única linha com os totais
                    with dpg.table_row():
                        dpg.add_text("")  # Nome (vazio)
                        dpg.add_text("", tag='status_text')  # Status (vazio)
                        Pcpu = dpg.add_text("27%", tag="cpu_total", show_label=True)
                        Pmem =dpg.add_text("71%", tag="mem_total")
                        Pdisc =dpg.add_text("0%", tag="disk_total")
                        Pgpu =dpg.add_text("0%", tag="gpu_total")
                        dpg.add_text("")  # Mecanismo GPU (vazio)

                        dpg.bind_item_font(Pcpu, font_normal)
                        dpg.bind_item_font(Pmem, font_normal)
                        dpg.bind_item_font(Pdisc, font_normal)
                        dpg.bind_item_font(Pgpu, font_normal)

                    with dpg.table_row():
                        dpg.add_text("")

                dpg.bind_item_theme(Ptable, Ptable_theme)

                #############################################################
                with dpg.theme() as Tprocess:
                    with dpg.theme_component(dpg.mvTable):
                        dpg.add_theme_color(dpg.mvThemeCol_TableHeaderBg, (0, 0, 0, 0))
                        dpg.add_theme_color()

                with dpg.theme() as scrollbar_theme:
                    with dpg.theme_component():
                        # Scrollbar (a barra em si)
                        dpg.add_theme_color(dpg.mvThemeCol_ScrollbarBg, (45, 45, 48))  # Fundo da scrollbar
                        dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrab, (85, 85, 85))  # A "barra" que você arrasta
                        dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrabHovered, (100, 100, 100))  # Hover
                        dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrabActive, (120, 120, 120))  # Quando clicado

                        # Tamanho da scrollbar
                        dpg.add_theme_style(dpg.mvStyleVar_ScrollbarSize, 14)  # Largura (padrão é mais largo)
                        dpg.add_theme_style(dpg.mvStyleVar_ScrollbarRounding, 0)  # Sem bordas arredondadas


                # Processes Table
                with dpg.table(
                        header_row=True,
                        resizable=False,
                        sortable=True,
                        reorderable=True,
                        row_background=True,
                        borders_innerH=True,
                        borders_outerH=True,
                        borders_innerV=True,
                        borders_outerV=True,
                        scrollY=True,
                        policy=dpg.mvTable_SizingStretchProp,
                        tag='process_table',
                        context_menu_in_body=False,


                ):


                    dpg.add_table_column(label="Nome",width_stretch=False,width_fixed=False,init_width_or_weight=1)
                    dpg.add_table_column(label="Status",width_fixed=True)
                    dpg.add_table_column(label="CPU",width_fixed=True, tag='CPUHEADER',)
                    dpg.add_table_column(label="Memória",width_fixed=True)
                    dpg.add_table_column(label="Disco",width_fixed=True)
                    dpg.add_table_column(label="GPU",width_fixed=True)
                    dpg.add_table_column(label="Mecanismo de GPU",width_fixed=True)

                    dpg.bind_item_theme('process_table',Tprocess)
                    dpg.bind_item_theme('process_table',scrollbar_theme)


                    def clear_table():
                        children = dpg.get_item_children("process_table", 1)
                        if children:
                            for row in children:
                                dpg.delete_item(row)


                    # Generic icon generator RGB
                    generic_icon_data = []
                    for i in range(0, 16 * 16):
                        generic_icon_data.append(0 / 255)
                        generic_icon_data.append(255 / 255)
                        generic_icon_data.append(0 / 255)
                        generic_icon_data.append(255 / 255)

                    with dpg.texture_registry(show=False):
                        # Criar textura de 16x16 pixels
                        dpg.add_static_texture(width=16, height=16, default_value=generic_icon_data,
                                               tag="generic_icon_old")

                    width, height, channels, data = dpg.load_image("../assets/cache/process.png")

                    with dpg.texture_registry(show=False):
                        # Criar textura de 16x16 pixels
                        dpg.add_static_texture(width=640, height=165, default_value=data,
                                               tag="generic_icon")

                    def add_process(nome='?',
                                    status="?",
                                    cpu='?',
                                    mem="?",
                                    disk="?",
                                    gpu='?',
                                    pid='?',
                                    icon='?'):

                        with dpg.table_row(parent='process_table'):
                            with dpg.group(horizontal=True):
                                if icon == None:
                                    dpg.add_text("  ")
                                    dpg.add_image(texture_tag='generic_icon', width=17, height=10)
                                    dpg.add_text(nome)
                                else:
                                    dpg.add_text("  ")
                                    dpg.add_image(texture_tag=icon, width=16, height=16)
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

                    def refresh_table():
                        clear_table()
                        processes = list_processes(SupressLog=True)

                        for p in processes:
                            if p.icon is not None:
                                with dpg.texture_registry(show=False):
                                    icon_texture = dpg.add_static_texture(width=16, height=16, default_value=p.icon)
                                add_process(nome=p.name,icon=icon_texture, pid=p.pid)
                            else:
                                add_process(nome=p.name, icon=None, pid=p.pid)


                # Overlay to omiss the not desirable things
                with dpg.window(
                        label="overlay",
                        tag="overlay_window",
                        no_title_bar=True,
                        no_background=True,
                        no_resize=True,
                        no_move=False,  # ou True se quiser fixar,
                        autosize=False):
                    with dpg.theme() as ladrao_btn:
                        with dpg.theme_component():
                            dpg.add_theme_color(dpg.mvColorButton, (0, 0, 0, 0))
                            dpg.add_theme_color(dpg.mvThemeCol_Button, (0, 0, 0,0))
                            dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (0, 0, 0, 0))
                            dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (0, 0, 0, 0))

                    dpg.add_button(label="", width=450, tag='ladrao_btn',height=12,pos=[0,55])
                    dpg.bind_item_theme('ladrao_btn', ladrao_btn)
                    dpg.add_image("texture_tag", height=12, width=450, pos=[7, 55], tag='column_omisser')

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

    dpg.create_viewport(title='TaskManagerApp', width=800,height=400,min_width=500)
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

    refresh_table()
    thread = threading.Thread(target=aplicarDarkTitle, daemon=True)
    thread.start()
    dpg.set_primary_window("main_window", value=True)

    def pos_columP():
        cpupos = dpg.get_item_pos('status_text')

        return cpupos

    while dpg.is_dearpygui_running():
        # get pos [x,y] da status column
        value = pos_columP()

        dpg.render_dearpygui_frame()

        # x,y -> [x,y] == [x[0],y[1]]
        adapted_value = [value[0] - 20, value[1] - 25]
        # seta overlay no status column
        dpg.set_item_pos('overlay_window', adapted_value)


    dpg.start_dearpygui()
    dpg.destroy_context()

run_ui()