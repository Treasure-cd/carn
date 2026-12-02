from nicegui import context, ui
from carn_gui import theme
from carn_gui.tabs import installed, notes, projects

ui.add_head_html('''
    <style>
        /* Width and height of the scrollbar */
        ::-webkit-scrollbar {
            width: 10px;
            height: 10px;
        }
        /* Track (background) */
        ::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 5px;
        }
        /* Thumb (the draggable slider) */
        ::-webkit-scrollbar-thumb {
            background: #888;
            border-radius: 5px;
        }
        /* Thumb on hover */
        ::-webkit-scrollbar-thumb:hover {
            background: #555;
        }
    </style>
''', shared=True)



@ui.page('/')
def index():
    context.client.content.classes('p-0')
    ui.colors(primary=theme.system_accent())
    theme.apply_global_css()
    context.client.content.classes('p-0')
    with ui.tabs().props('align=left dense no-caps indicator-color=primary active-color=primary').classes('w-full') as tabs:
        t_inst = ui.tab('Installed')
        t_notes = ui.tab('Notes')
        t_proj = ui.tab('Projects')
    with ui.tab_panels(tabs, value=t_inst).classes('w-full').style('padding: 0'):
        with ui.tab_panel(t_inst):
            installed.build()
        with ui.tab_panel(t_notes):
            notes.build()
        with ui.tab_panel(t_proj):
            projects.build()


def main():
    ui.run(title='Carn', native=True, window_size=(900, 600), reload=False, dark=None)


if __name__ in {'__main__', '__mp_main__'}:
    main()
