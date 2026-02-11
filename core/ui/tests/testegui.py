import dearpygui.dearpygui as dpg
from core.winapi import list_processes

dpg.create_context()

# teste funcional com load png
#width, height, channels, data = dpg.load_image("../assets/cache/testeicone.png")



#with dpg.texture_registry(show=False):
#    dpg.add_static_texture(width=320, height=320, default_value=data, tag="texture_tag")

# Criar janela
with dpg.window(label='Test', tag='main', width=600, height=900):
    with dpg.table(header_row=True, tag='table'):
        dpg.add_table_column(label="Nome")
        dpg.add_table_column(label="CPU")

        def addhProcess(texture, text1):
            with dpg.table_row():
                with dpg.group(horizontal=True):
                    dpg.add_image(texture)
                    dpg.add_text(text1)
                dpg.add_text("5%")

        processes = list_processes(SupressLog=True)
        for hProcess in processes:
            # Debug only:
            #print(f'{hProcess.name:<30}', '|', f'{hProcess.pid:>5}', '|', f'{hProcess.icon}')
            if hProcess.icon is not None:
                with dpg.texture_registry(show=False):
                    texture = dpg.add_static_texture(width=16, height=16, default_value=hProcess.icon)
                addhProcess(texture=texture,text1=hProcess.name)




dpg.create_viewport(title='Test Icons', width=1000, height=500, x_pos=400)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.set_primary_window("main", True)
dpg.start_dearpygui()
dpg.destroy_context()