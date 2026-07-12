import tkinter as tk
from tkinter import messagebox, ttk

import requests


API_URL = "http://localhost:4000/pedidos"

COLOR_FONDO = "#dfe7f1"
COLOR_PANEL = "#ffffff"
COLOR_PRIMARIO = "#2f6db3"
COLOR_PRIMARIO_OSCURO = "#24588e"
COLOR_PRIMARIO_SUAVE = "#edf4fb"
COLOR_BORDE = "#aebdcd"
COLOR_TEXTO = "#1f1f1f"
COLOR_MUTED = "#4f6074"
COLOR_SUBTEXTO = "#7b8794"
COLOR_PELIGRO = "#b33630"
COLOR_PELIGRO_OSCURO = "#922a25"
COLOR_GRIS_BOTON = "#e6ecf4"
COLOR_GRIS_BOTON_ACTIVO = "#d4deea"
COLOR_CABECERA_TABLA = "#d8e3ef"
COLOR_FILA_ALTERNA = "#f4f7fb"
ESTADOS = ["pendiente", "procesando", "enviado", "entregado"]


def limpiar_tabla():
    for row in tabla.get_children():
        tabla.delete(row)


def mostrar_estado(texto, color=COLOR_MUTED):
    label_estado.config(text=texto, foreground=color)


def rut_valido(rut):
    rut_limpio = rut.replace(".", "").replace("-", "").strip().lower()

    if len(rut_limpio) < 2 or not rut_limpio[:-1].isdigit():
        return False

    cuerpo = rut_limpio[:-1]
    digito = rut_limpio[-1]
    suma = 0
    multiplo = 2

    for caracter in reversed(cuerpo):
        suma += int(caracter) * multiplo
        multiplo = 2 if multiplo == 7 else multiplo + 1

    esperado = 11 - (suma % 11)
    if esperado == 11:
        verificador = "0"
    elif esperado == 10:
        verificador = "k"
    else:
        verificador = str(esperado)

    return digito == verificador


def existe_id_pedido(id_pedido):
    try:
        res = requests.get(f"{API_URL}/{id_pedido}", timeout=5)
        if res.status_code == 404:
            return False
        res.raise_for_status()
        return True
    except requests.RequestException:
        raise


def construir_payload():
    return {
        "idPedido": int(entry_id.get()),
        "cliente": {
            "rut": entry_rut.get().strip(),
            "nombre": entry_nombre.get().strip(),
        },
        "productos": [
            {
                "nombre": entry_producto.get().strip(),
                "precio": int(entry_precio.get()),
                "cantidad": int(entry_cantidad.get()),
            }
        ],
        "estado": combo_estado.get().strip(),
    }


def cargar_pedido_en_formulario(pedido):
    entry_id.delete(0, tk.END)
    entry_id.insert(0, pedido.get("idPedido", ""))

    entry_rut.delete(0, tk.END)
    entry_rut.insert(0, pedido.get("cliente", {}).get("rut", ""))

    entry_nombre.delete(0, tk.END)
    entry_nombre.insert(0, pedido.get("cliente", {}).get("nombre", ""))

    producto = pedido.get("productos", [{}])[0]
    entry_producto.delete(0, tk.END)
    entry_producto.insert(0, producto.get("nombre", ""))

    entry_precio.delete(0, tk.END)
    entry_precio.insert(0, producto.get("precio", ""))

    entry_cantidad.delete(0, tk.END)
    entry_cantidad.insert(0, producto.get("cantidad", ""))

    combo_estado.set(pedido.get("estado", "pendiente"))


def cargar_datos():
    limpiar_tabla()
    mostrar_estado("Cargando pedidos...")

    try:
        res = requests.get(API_URL, timeout=5)
        res.raise_for_status()
        datos = res.json()
    except requests.RequestException as error:
        mostrar_estado("No se pudieron cargar los pedidos.", COLOR_PELIGRO)
        messagebox.showerror("Error de conexion", f"No se pudo conectar al servidor:\n{error}")
        return

    for indice, p in enumerate(datos):
        etiqueta = "par" if indice % 2 == 0 else "impar"
        producto = p.get("productos", [{}])[0]
        tabla.insert(
            "",
            "end",
            values=(
                p.get("idPedido", ""),
                p.get("cliente", {}).get("rut", ""),
                p.get("cliente", {}).get("nombre", ""),
                producto.get("nombre", ""),
                f"${producto.get('precio', 0):,}".replace(",", "."),
                producto.get("cantidad", ""),
                f"${p.get('total', 0):,}".replace(",", "."),
                p.get("estado", ""),
            ),
            tags=(etiqueta,),
        )

    mostrar_estado(f"{len(datos)} pedido(s) cargado(s).", COLOR_PRIMARIO)


def validar_formulario():
    if not entry_id.get().strip():
        messagebox.showwarning("Dato faltante", "Ingresa el ID del pedido.")
        entry_id.focus()
        return False

    if not entry_rut.get().strip():
        messagebox.showwarning("Dato faltante", "Ingresa el RUT del cliente.")
        entry_rut.focus()
        return False

    if not entry_nombre.get().strip():
        messagebox.showwarning("Dato faltante", "Ingresa el nombre del cliente.")
        entry_nombre.focus()
        return False

    if not rut_valido(entry_rut.get().strip()):
        messagebox.showwarning("Dato invalido", "Ingresa un RUT valido. Ejemplo: 17767351-k")
        entry_rut.focus()
        return False

    if not entry_producto.get().strip():
        messagebox.showwarning("Dato faltante", "Ingresa el producto.")
        entry_producto.focus()
        return False

    if not combo_estado.get().strip():
        messagebox.showwarning("Dato faltante", "Selecciona el estado del pedido.")
        combo_estado.focus()
        return False

    try:
        int(entry_id.get())
    except ValueError:
        messagebox.showwarning("Dato invalido", "El ID del pedido debe ser numerico.")
        entry_id.focus()
        return False

    try:
        int(entry_precio.get())
    except ValueError:
        messagebox.showwarning("Dato invalido", "El precio debe ser numerico.")
        entry_precio.focus()
        return False

    try:
        int(entry_cantidad.get())
    except ValueError:
        messagebox.showwarning("Dato invalido", "La cantidad debe ser numerica.")
        entry_cantidad.focus()
        return False

    return True


def limpiar_formulario():
    entry_id.delete(0, tk.END)
    entry_rut.delete(0, tk.END)
    entry_nombre.delete(0, tk.END)
    entry_producto.delete(0, tk.END)
    entry_precio.delete(0, tk.END)
    entry_cantidad.delete(0, tk.END)
    combo_estado.set("pendiente")
    entry_id.focus()
    mostrar_estado("Formulario limpio.")


def crear_pedido():
    if not validar_formulario():
        return

    data = construir_payload()

    try:
        if existe_id_pedido(data["idPedido"]):
            messagebox.showwarning("ID duplicado", f"Ya existe un pedido con ID {data['idPedido']}.")
            entry_id.focus()
            return
    except requests.RequestException as error:
        mostrar_estado("No se pudo validar el ID del pedido.", COLOR_PELIGRO)
        messagebox.showerror("Error de conexion", f"No se pudo validar el ID del pedido:\n{error}")
        return

    try:
        res = requests.post(API_URL, json=data, timeout=5)
        res.raise_for_status()
    except requests.HTTPError as error:
        mensaje = "No se pudo crear el pedido."
        try:
            mensaje = error.response.json().get("error", mensaje)
        except Exception:
            pass
        mostrar_estado(mensaje, COLOR_PELIGRO)
        messagebox.showerror("Error al crear", mensaje)
    except requests.RequestException as error:
        mostrar_estado("No se pudo crear el pedido.", COLOR_PELIGRO)
        messagebox.showerror("Error de conexion", f"No se pudo crear el pedido:\n{error}")
        return

    messagebox.showinfo("Pedido creado", "El pedido fue registrado correctamente.")
    limpiar_formulario()
    cargar_datos()


def consultar_pedido():
    id_pedido = entry_id.get().strip()

    if not id_pedido:
        messagebox.showwarning("Dato faltante", "Ingresa el ID del pedido a consultar.")
        entry_id.focus()
        return

    try:
        res = requests.get(f"{API_URL}/{id_pedido}", timeout=5)
        res.raise_for_status()
        pedido = res.json()
    except requests.HTTPError:
        mostrar_estado(f"No existe el pedido {id_pedido}.", COLOR_PELIGRO)
        messagebox.showwarning("Pedido no encontrado", f"No se encontro el pedido {id_pedido}.")
        return
    except requests.RequestException as error:
        mostrar_estado("No se pudo consultar el pedido.", COLOR_PELIGRO)
        messagebox.showerror("Error de conexion", f"No se pudo consultar el pedido:\n{error}")
        return

    cargar_pedido_en_formulario(pedido)
    mostrar_estado(f"Pedido {id_pedido} cargado en el formulario.", COLOR_PRIMARIO)


def actualizar_pedido():
    if not validar_formulario():
        return

    id_pedido = entry_id.get().strip()
    data = construir_payload()

    try:
        res = requests.put(f"{API_URL}/{id_pedido}", json=data, timeout=5)
        res.raise_for_status()
    except requests.HTTPError:
        mostrar_estado(f"No existe el pedido {id_pedido}.", COLOR_PELIGRO)
        messagebox.showwarning("Pedido no encontrado", f"No se encontro el pedido {id_pedido}.")
        return
    except requests.RequestException as error:
        mostrar_estado("No se pudo actualizar el pedido.", COLOR_PELIGRO)
        messagebox.showerror("Error de conexion", f"No se pudo actualizar el pedido:\n{error}")
        return

    messagebox.showinfo("Pedido actualizado", f"El pedido {id_pedido} fue actualizado correctamente.")
    cargar_datos()


def eliminar_pedido():
    id_pedido = entry_id.get().strip()

    if not id_pedido:
        seleccionado = tabla.selection()
        if seleccionado:
            id_pedido = tabla.item(seleccionado[0], "values")[0]

    if not id_pedido:
        messagebox.showwarning("Dato faltante", "Ingresa o selecciona el ID del pedido a eliminar.")
        return

    confirmar = messagebox.askyesno(
        "Eliminar pedido",
        f"Seguro que deseas eliminar el pedido {id_pedido}?",
    )

    if not confirmar:
        return

    try:
        res = requests.delete(f"{API_URL}/{id_pedido}", timeout=5)
        res.raise_for_status()
    except requests.RequestException as error:
        mostrar_estado("No se pudo eliminar el pedido.", COLOR_PELIGRO)
        messagebox.showerror("Error de conexion", f"No se pudo eliminar el pedido:\n{error}")
        return

    mostrar_estado(f"Pedido {id_pedido} eliminado.", COLOR_PRIMARIO)
    cargar_datos()


def completar_id_desde_tabla(_event):
    seleccionado = tabla.selection()
    if not seleccionado:
        return

    valores = tabla.item(seleccionado[0], "values")
    entry_id.delete(0, tk.END)
    entry_id.insert(0, valores[0])
    consultar_pedido()


def crear_label(parent, texto, fila):
    label = ttk.Label(parent, text=texto, style="Form.TLabel")
    label.grid(row=fila, column=0, sticky="w", pady=(5, 2))
    return label


def crear_entry(parent, fila):
    entry = ttk.Entry(parent, style="Form.TEntry")
    entry.grid(row=fila, column=0, sticky="ew")
    return entry


root = tk.Tk()
root.title("ComercioTech - Gestion de pedidos")
root.geometry("1100x720")
root.minsize(1020, 680)
root.configure(bg=COLOR_FONDO)

style = ttk.Style()
style.theme_use("clam")
style.configure("Main.TFrame", background=COLOR_FONDO)
style.configure("Panel.TFrame", background=COLOR_PANEL, relief="solid", borderwidth=1)
style.configure("Header.TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=("Segoe UI", 24, "bold"))
style.configure("Subtitle.TLabel", background=COLOR_FONDO, foreground=COLOR_MUTED, font=("Segoe UI", 10))
style.configure("Badge.TLabel", background=COLOR_FONDO, foreground=COLOR_MUTED, font=("Segoe UI", 9))
style.configure("Section.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXTO, font=("Segoe UI", 12, "bold"))
style.configure("Body.TLabel", background=COLOR_PANEL, foreground=COLOR_MUTED, font=("Segoe UI", 8))
style.configure("Status.TLabel", background=COLOR_PANEL, foreground=COLOR_MUTED, font=("Segoe UI", 8))
style.configure("Form.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXTO, font=("Segoe UI", 9, "bold"))
style.configure(
    "Form.TEntry",
    fieldbackground="#ffffff",
    foreground=COLOR_TEXTO,
    padding=6,
    bordercolor=COLOR_BORDE,
    lightcolor=COLOR_BORDE,
    darkcolor=COLOR_BORDE,
    insertcolor=COLOR_TEXTO,
)
style.map(
    "Form.TEntry",
    bordercolor=[("focus", COLOR_PRIMARIO)],
    lightcolor=[("focus", COLOR_PRIMARIO)],
    darkcolor=[("focus", COLOR_PRIMARIO)],
)
style.configure(
    "Form.TCombobox",
    fieldbackground="#ffffff",
    foreground=COLOR_TEXTO,
    padding=6,
    bordercolor=COLOR_BORDE,
    lightcolor=COLOR_BORDE,
    darkcolor=COLOR_BORDE,
    arrowsize=12,
)
style.map(
    "Form.TCombobox",
    bordercolor=[("focus", COLOR_PRIMARIO), ("readonly", COLOR_BORDE)],
    lightcolor=[("focus", COLOR_PRIMARIO), ("readonly", COLOR_BORDE)],
    darkcolor=[("focus", COLOR_PRIMARIO), ("readonly", COLOR_BORDE)],
    fieldbackground=[("readonly", "#ffffff")],
    selectbackground=[("readonly", "#ffffff")],
    selectforeground=[("readonly", COLOR_TEXTO)],
)
style.configure("Accent.TButton", background=COLOR_PRIMARIO, foreground="#ffffff", font=("Segoe UI", 9, "bold"), padding=5, borderwidth=1)
style.map("Accent.TButton", background=[("active", COLOR_PRIMARIO_OSCURO)])
style.configure("Ghost.TButton", background=COLOR_GRIS_BOTON, foreground=COLOR_TEXTO, font=("Segoe UI", 9), padding=5, borderwidth=1)
style.map("Ghost.TButton", background=[("active", COLOR_GRIS_BOTON_ACTIVO)])
style.configure("Danger.TButton", background=COLOR_PELIGRO, foreground="#ffffff", font=("Segoe UI", 9, "bold"), padding=5, borderwidth=1)
style.map("Danger.TButton", background=[("active", COLOR_PELIGRO_OSCURO)])
style.configure("TScrollbar", background="#d7dee8", troughcolor="#f8fafc", bordercolor=COLOR_BORDE, arrowcolor=COLOR_MUTED)
style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=COLOR_TEXTO, rowheight=30, font=("Segoe UI", 9), bordercolor=COLOR_BORDE, lightcolor=COLOR_BORDE, darkcolor=COLOR_BORDE)
style.configure("Treeview.Heading", background=COLOR_CABECERA_TABLA, foreground=COLOR_TEXTO, font=("Segoe UI", 9, "bold"), padding=(8, 6))
style.map("Treeview", background=[("selected", COLOR_PRIMARIO)], foreground=[("selected", "#ffffff")])

contenedor = ttk.Frame(root, padding=20, style="Main.TFrame")
contenedor.pack(fill="both", expand=True)
contenedor.columnconfigure(0, weight=1)
contenedor.rowconfigure(1, weight=1)

header = ttk.Frame(contenedor, style="Main.TFrame")
header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
header.columnconfigure(0, weight=1)

ttk.Label(header, text="ComercioTech", style="Header.TLabel").grid(row=0, column=0, sticky="w")
ttk.Label(header, text="Gestion simple de pedidos, clientes y productos.", style="Subtitle.TLabel").grid(row=1, column=0, sticky="w", pady=(3, 0))
ttk.Label(header, text="API local conectada", style="Badge.TLabel").grid(row=0, column=1, rowspan=2, sticky="e")

contenido = ttk.Frame(contenedor, style="Main.TFrame")
contenido.grid(row=1, column=0, sticky="nsew")
contenido.columnconfigure(0, weight=0)
contenido.columnconfigure(1, weight=1)
contenido.rowconfigure(0, weight=1)

panel_form_wrapper = ttk.Frame(contenido, style="Panel.TFrame")
panel_form_wrapper.grid(row=0, column=0, sticky="ns", padx=(0, 18))
panel_form_wrapper.rowconfigure(0, weight=1)
panel_form_wrapper.columnconfigure(0, weight=1)

canvas_form = tk.Canvas(panel_form_wrapper, bg=COLOR_PANEL, highlightthickness=0, bd=0, width=300)
canvas_form.grid(row=0, column=0, sticky="nsew")

scroll_form = ttk.Scrollbar(panel_form_wrapper, orient="vertical", command=canvas_form.yview)
scroll_form.grid(row=0, column=1, sticky="ns")
canvas_form.configure(yscrollcommand=scroll_form.set)

panel_form = ttk.Frame(canvas_form, padding=10, style="Panel.TFrame")
panel_form.columnconfigure(0, weight=1)
panel_form_window = canvas_form.create_window((0, 0), window=panel_form, anchor="nw")

ttk.Label(panel_form, text="Gestion de pedidos", style="Section.TLabel").grid(row=0, column=0, sticky="w")
ttk.Separator(panel_form, orient="horizontal").grid(row=1, column=0, sticky="ew", pady=(4, 6))

botones_form = ttk.Frame(panel_form, style="Panel.TFrame")
botones_form.grid(row=2, column=0, sticky="ew", pady=(0, 6))
botones_form.columnconfigure(0, weight=1)

ttk.Button(botones_form, text="Crear pedido", command=crear_pedido, style="Accent.TButton").grid(row=0, column=0, sticky="ew", pady=(0, 4))
ttk.Button(botones_form, text="Consultar", command=consultar_pedido, style="Ghost.TButton").grid(row=1, column=0, sticky="ew", pady=(0, 4))
ttk.Button(botones_form, text="Actualizar", command=actualizar_pedido, style="Ghost.TButton").grid(row=2, column=0, sticky="ew", pady=(0, 4))
ttk.Button(botones_form, text="Eliminar", command=eliminar_pedido, style="Danger.TButton").grid(row=3, column=0, sticky="ew", pady=(0, 4))
ttk.Button(botones_form, text="Limpiar", command=limpiar_formulario, style="Ghost.TButton").grid(row=4, column=0, sticky="ew")

crear_label(panel_form, "ID pedido", 3)
entry_id = crear_entry(panel_form, 4)

crear_label(panel_form, "RUT cliente", 5)
entry_rut = crear_entry(panel_form, 6)

crear_label(panel_form, "Nombre cliente", 7)
entry_nombre = crear_entry(panel_form, 8)

crear_label(panel_form, "Producto", 9)
entry_producto = crear_entry(panel_form, 10)

crear_label(panel_form, "Precio", 11)
entry_precio = crear_entry(panel_form, 12)

crear_label(panel_form, "Cantidad", 13)
entry_cantidad = crear_entry(panel_form, 14)

crear_label(panel_form, "Estado", 15)
combo_estado = ttk.Combobox(panel_form, values=ESTADOS, state="readonly", style="Form.TCombobox")
combo_estado.grid(row=16, column=0, sticky="ew")
combo_estado.set("pendiente")


def actualizar_scroll_form(_event=None):
    canvas_form.configure(scrollregion=canvas_form.bbox("all"))


def ajustar_ancho_formulario(event):
    canvas_form.itemconfigure(panel_form_window, width=event.width)


def desplazar_formulario_rueda(event):
    if event.delta:
        canvas_form.yview_scroll(int(-1 * (event.delta / 120)), "units")
    elif event.num == 4:
        canvas_form.yview_scroll(-1, "units")
    elif event.num == 5:
        canvas_form.yview_scroll(1, "units")


def activar_scroll_formulario(_event):
    canvas_form.bind_all("<MouseWheel>", desplazar_formulario_rueda)
    canvas_form.bind_all("<Button-4>", desplazar_formulario_rueda)
    canvas_form.bind_all("<Button-5>", desplazar_formulario_rueda)


def desactivar_scroll_formulario(_event):
    canvas_form.unbind_all("<MouseWheel>")
    canvas_form.unbind_all("<Button-4>")
    canvas_form.unbind_all("<Button-5>")


panel_form.bind("<Configure>", actualizar_scroll_form)
canvas_form.bind("<Configure>", ajustar_ancho_formulario)
canvas_form.bind("<Enter>", activar_scroll_formulario)
canvas_form.bind("<Leave>", desactivar_scroll_formulario)
panel_form.bind("<Enter>", activar_scroll_formulario)
panel_form.bind("<Leave>", desactivar_scroll_formulario)

panel_tabla = ttk.Frame(contenido, padding=18, style="Panel.TFrame")
panel_tabla.grid(row=0, column=1, sticky="nsew")
panel_tabla.columnconfigure(0, weight=1)
panel_tabla.rowconfigure(4, weight=1)

barra_acciones = ttk.Frame(panel_tabla, style="Panel.TFrame")
barra_acciones.grid(row=0, column=0, sticky="ew")
barra_acciones.columnconfigure(0, weight=1)

ttk.Label(barra_acciones, text="Pedidos registrados", style="Section.TLabel").grid(row=0, column=0, sticky="w")
ttk.Label(barra_acciones, text="Selecciona una fila para cargarla en el formulario.", style="Body.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 0))

label_estado = ttk.Label(panel_tabla, text="Listo para cargar pedidos.", style="Status.TLabel")
label_estado.grid(row=1, column=0, sticky="w", pady=(10, 6))

ttk.Label(
    panel_tabla,
    text="Funciones disponibles: crear, consultar, actualizar, eliminar y visualizar pedidos.",
    style="Body.TLabel",
).grid(row=2, column=0, sticky="w", pady=(0, 10))

ttk.Separator(panel_tabla, orient="horizontal").grid(row=3, column=0, sticky="ew", pady=(0, 10))

tabla_frame = ttk.Frame(panel_tabla, style="Panel.TFrame")
tabla_frame.grid(row=4, column=0, sticky="nsew")
tabla_frame.columnconfigure(0, weight=1)
tabla_frame.rowconfigure(0, weight=1)

tabla = ttk.Treeview(
    tabla_frame,
    columns=("ID", "RUT", "Nombre", "Producto", "Precio", "Cantidad", "Total", "Estado"),
    show="headings",
    selectmode="browse",
)
tabla.heading("ID", text="ID pedido")
tabla.heading("RUT", text="RUT cliente")
tabla.heading("Nombre", text="Nombre cliente")
tabla.heading("Producto", text="Producto")
tabla.heading("Precio", text="Precio", anchor="center")
tabla.heading("Cantidad", text="Cantidad", anchor="center")
tabla.heading("Total", text="Total", anchor="center")
tabla.heading("Estado", text="Estado")
tabla.column("ID", width=70, anchor="center")
tabla.column("RUT", width=110, anchor="center")
tabla.column("Nombre", width=145)
tabla.column("Producto", width=120)
tabla.column("Precio", width=85, anchor="e")
tabla.column("Cantidad", width=70, anchor="center")
tabla.column("Total", width=100, anchor="e")
tabla.column("Estado", width=100, anchor="center")
tabla.grid(row=0, column=0, sticky="nsew")
tabla.bind("<<TreeviewSelect>>", completar_id_desde_tabla)
tabla.tag_configure("par", background="#ffffff")
tabla.tag_configure("impar", background=COLOR_FILA_ALTERNA)

scroll_y = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
scroll_y.grid(row=0, column=1, sticky="ns")
tabla.configure(yscrollcommand=scroll_y.set)

cargar_datos()
root.mainloop()
