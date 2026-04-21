from pathlib import Path

from srctools.vtf import VTF
import dearpygui.dearpygui as dpg

dpg.create_context()


def loadvtf(image: Path):
    with open(image, "rb") as f:
        vtf = VTF.read(f)
        vtf.load()
    frame = vtf.get()
    img = frame.to_PIL().convert("RGBA")
    w, h = img.size
    texture_data = [b / 255.0 for b in img.tobytes()]
    return w, h, texture_data, img


# fuck you *unfalls your back*
w, h, texture_data = 1, 1, [0.0, 0.0, 0.0, 0.0]
current_tex = "tex"
current_img = None  # yeah we keep the PIL around now

with dpg.texture_registry(tag="texreg"):
    dpg.add_static_texture(width=w, height=h, default_value=texture_data, tag=current_tex)


def resize_image():
    if not dpg.does_item_exist("image"):
        return

    # viewporting the window
    vw = dpg.get_viewport_width()
    vh = dpg.get_viewport_height()

    avail_w = vw - 16
    avail_h = vh - 60

    if avail_w <= 0 or avail_h <= 0:
        return

    # math,,,, woah
    aspect = w / h if h != 0 else 1
    if avail_w / avail_h > aspect:
        new_h, new_w = avail_h, avail_h * aspect
    else:
        new_w, new_h = avail_w, avail_w / aspect

    horizontal_gap = (avail_w - new_w) / 2
    vertical_gap = (avail_h - new_h) / 2

    dpg.configure_item("image", width=new_w, height=new_h)
    dpg.set_item_pos("image", [horizontal_gap, vertical_gap + 20])


def openfilepicker():
    dpg.show_item("file_dialog_id")


def export_dialog():
    if current_img is None:
        return
    dpg.show_item("export_dialog_id")


def export_selected(sender, app_data):
    path_str = app_data.get("file_path_name")
    if not path_str:
        return

    img = current_img
    path = Path(path_str)
    ext = path.suffix.lower()

    # PIL moment
    if ext in [".jpg", ".jpeg"]:
        # jpg hates alpha so we flatten it
        bg = img.convert("RGB")
        bg.save(path, "JPEG", quality=95)
    else:
        # default to png if they typed something else or .png
        if ext != ".png":
            path = path.with_suffix(".png")
        img.save(path, "PNG")


def file_selected(sender, app_data):
    path = app_data.get("file_path_name")
    if not path:
        return

    global w, h, texture_data, current_tex, current_img
    w, h, texture_data, current_img = loadvtf(path)

    # dpg PLEASE Let the texture go dude delete it send it to the image explosion room
    new_tex = dpg.add_static_texture(width=w, height=h, default_value=texture_data, parent="texreg")
    dpg.configure_item("image", texture_tag=new_tex)

    if dpg.does_item_exist(current_tex):
        dpg.delete_item(current_tex)

    current_tex = new_tex

    resize_image()


with dpg.window(tag="PrimaryWindow"):
    with dpg.menu_bar():
        with dpg.menu(label="File"):
            dpg.add_menu_item(label="Open", callback=openfilepicker)
            dpg.add_menu_item(label="Export", callback=export_dialog)
            dpg.add_menu_item(label="Exit", callback=lambda: dpg.stop_dearpygui())
    dpg.add_image(current_tex, tag="image")

# oh my god why is everything yellow
with dpg.file_dialog(
        directory_selector=False,
        show=False,
        tag="file_dialog_id",
        width=700,
        height=400,
        callback=file_selected
):
    dpg.add_file_extension(".vtf", color=(0, 255, 255, 255))

# same thing but for saving
with dpg.file_dialog(
        directory_selector=False,
        show=False,
        tag="export_dialog_id",
        width=700,
        height=400,
        callback=export_selected,
        default_filename="image.png"
):
    dpg.add_file_extension(".png")
    dpg.add_file_extension(".jpg")
    dpg.add_file_extension(".jpeg")

dpg.create_viewport(title='VTF Viewer', width=1200, height=800)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.set_primary_window("PrimaryWindow", True)

dpg.set_viewport_resize_callback(resize_image)

# center image
resize_image()

dpg.start_dearpygui()
dpg.destroy_context()