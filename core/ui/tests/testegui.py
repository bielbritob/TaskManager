import dearpygui.dearpygui as dpg

dpg.create_context()


def sincronizar_tabelas():
    # Obtém a largura real das colunas da Tabela 1 (Header)
    # Importante: dpg.get_item_width só funciona após o render
    w1 = dpg.get_item_width("col_1_ref")
    w2 = dpg.get_item_width("col_2_ref")

    # Aplica na Tabela 2 (Conteúdo sem header)
    dpg.set_item_width("col_1_target", w1)
    dpg.set_item_width("col_2_target", w2)


with dpg.window(label="Sincronizador", width=400, tag='o'):
    # TABELA 1 (A que dita as larguras)
    with dpg.table(header_row=True, resizable=True, tag="tabela_header"):
        dpg.add_table_column(label="Nome", tag="col_1_ref")
        dpg.add_table_column(label="Status", tag="col_2_ref")
        # Callback para ajustar quando o usuário redimensionar
        dpg.set_item_callback("tabela_header", sincronizar_tabelas)

    dpg.add_spacer(height=10)

    # TABELA 2 (A que deve alinhar)
    with dpg.table(header_row=True):
        dpg.add_table_column(tag="col_1_target")
        dpg.add_table_column(tag="col_2_target")
        with dpg.table_row():
            dpg.add_text("Tarefa A")
            dpg.add_text("Concluído")

dpg.create_viewport()
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.set_primary_window('o',True)
# Precisamos esperar um frame para os tamanhos existirem
dpg.render_dearpygui_frame()
sincronizar_tabelas()

dpg.start_dearpygui()
dpg.render_dearpygui_frame()
sincronizar_tabelas()
dpg.destroy_context()
