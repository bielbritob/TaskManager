import dearpygui.dearpygui as dpg

dpg.create_context()


def popup_callback(sender, app_data, user_data):
    """Callback function for the popup menu items."""
    print(f"Action '{user_data[0]}' selected for Row ID: {user_data[1]}")
    # Hide the popup after an item is clicked (optional, as it hides automatically when clicked away)
    # dpg.configure_item(sender, show=False) # This would hide the menu item, not the whole popup


with dpg.window(label="Table with Popups Example"):
    with dpg.table(header_row=True, borders_innerH=True, borders_outerH=True, borders_innerV=True, borders_outerV=True):
        dpg.add_table_column(label="ID")
        dpg.add_table_column(label="Name")
        dpg.add_table_column(label="Action")

        for row_id in range(1, 5):
            # Create a unique tag for the popup associated with this row
            popup_tag = f"row_popup_{row_id}"

            with dpg.table_row():
                # Add a selectable to make the whole row area clickable for the popup
                # Use span_columns=True so the selectable covers the entire row width
                dpg.add_selectable(span_columns=True, tag=f"selectable_{row_id}")

                # Attach the popup to the *last item created* (the selectable)
                with dpg.popup(dpg.last_item(), tag=popup_tag):
                    dpg.add_menu_item(label="Edit", callback=popup_callback, user_data=["Edit", row_id])
                    dpg.add_menu_item(label="Delete", callback=popup_callback, user_data=["Delete", row_id])
                    dpg.add_separator()
                    dpg.add_text(f"Row {row_id} details...")

                # Add actual content to the cells within the row
                # Note: content items should be added after the selectable and its popup definition
                dpg.add_text(f"{row_id}", parent=f"selectable_{row_id}")
                dpg.add_text(f"Item {row_id}", parent=f"selectable_{row_id}")
                dpg.add_button(label="Click me", parent=f"selectable_{row_id}",
                               callback=lambda s, a, u: print(f"Button clicked in Row ID: {u}"), user_data=row_id)

dpg.create_viewport(title='Dear PyGui Table Popup', width=500, height=300)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.start_dearpygui()
dpg.destroy_context()
