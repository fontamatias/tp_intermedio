"""
distribucionvista.py

Vista (UI) del subsistema de Distribución / Ventas usando Tkinter.

Responsabilidades:
- Mostrar información contextual (fecha y usuario logueado).
- Visualizar el stock disponible (motos OK) en una tabla.
- Permitir generar un pedido/venta mediante un formulario.
- Mostrar el historial de pedidos/ventas registrados.

La vista se comunica únicamente con el controlador recibido por parámetro,
quien a su vez delega la lógica en los modelos.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date


class DistribucionVista:
    """
    Ventana principal de Distribución / Ventas.

    Args:
        controlador: ControladorDistribucion (o un objeto compatible) que expone:
            - listar_stock()
            - crear_pedido(num_moto, num_chasis, cantidad, comprador, darsena)
            - listar_ventas()
        usuario (str): Nombre del usuario autenticado (se muestra en pantalla).

    Attributes:
        root (tk.Tk): Ventana principal.
        tree_stock (ttk.Treeview): Tabla de stock disponible.
        tree_ventas (ttk.Treeview): Tabla de ventas/pedidos registrados.
        num_moto, num_chasis, cantidad, comprador, darsena (tk.Entry): Entradas del formulario.
    """

    def __init__(self, controlador, usuario):
        """
        Construye la interfaz, inicializa componentes y arranca el loop principal.

        Nota:
            Este constructor llama a `self.root.mainloop()`. Esto implica que al
            instanciar la clase se bloquea el flujo hasta que se cierre la ventana.
        """
        self.controlador = controlador
        self.usuario = usuario

        self.root = tk.Tk()
        self.root.title("Distribución / Ventas")

        hoy = date.today().isoformat()
        tk.Label(self.root, text=f"Fecha: {hoy}", font=("Arial", 12, "bold")).pack()
        tk.Label(self.root, text=f"Usuario: {usuario}", font=("Arial", 12, "bold")).pack()

        # Stock
        tk.Label(self.root, text="Stock de motos (Moto, Motor)").pack()
        self.tree_stock = ttk.Treeview(self.root, columns=("moto", "motor"), show="headings", height=6)
        self.tree_stock.heading("moto", text="Moto")
        self.tree_stock.heading("motor", text="Motor")
        self.tree_stock.pack()

        # Formulario de venta
        form = tk.Frame(self.root)
        form.pack(pady=8)

        tk.Label(form, text="Número moto:").grid(row=0, column=0, sticky="e")
        self.num_moto = tk.Entry(form)
        self.num_moto.grid(row=0, column=1)

        tk.Label(form, text="Número chasis:").grid(row=1, column=0, sticky="e")
        self.num_chasis = tk.Entry(form)
        self.num_chasis.grid(row=1, column=1)

        tk.Label(form, text="Cantidad:").grid(row=2, column=0, sticky="e")
        self.cantidad = tk.Entry(form)
        self.cantidad.insert(0, "1")
        self.cantidad.grid(row=2, column=1)

        tk.Label(form, text="Comprador:").grid(row=3, column=0, sticky="e")
        self.comprador = tk.Entry(form)
        self.comprador.grid(row=3, column=1)

        tk.Label(form, text="Dársena:").grid(row=4, column=0, sticky="e")
        self.darsena = tk.Entry(form)
        self.darsena.grid(row=4, column=1)

        tk.Button(
            self.root,
            text="Generar pedido / Vender",
            bg="#00A884",
            fg="white",
            command=self.vender
        ).pack(pady=6)

        tk.Button(self.root, text="Actualizar stock", command=self.actualizar_stock).pack()

        # Ventana de ventas realizadas
        tk.Label(self.root, text="Pedidos / Ventas registradas").pack(pady=(10, 0))
        self.tree_ventas = ttk.Treeview(
            self.root,
            columns=("pedido", "moto", "chasis", "cant", "comprador", "darsena", "fecha"),
            show="headings",
            height=6
        )
        for col, txt in [
            ("pedido", "Pedido"),
            ("moto", "Moto"),
            ("chasis", "Chasis"),
            ("cant", "Cant"),
            ("comprador", "Comprador"),
            ("darsena", "Darsena"),
            ("fecha", "Fecha"),
        ]:
            self.tree_ventas.heading(col, text=txt)
        self.tree_ventas.pack()

        self.actualizar_stock()
        self.actualizar_ventas()
        self.root.mainloop()

    def actualizar_stock(self):
        """
        Refresca la tabla de stock.

        Limpia el Treeview y vuelve a cargarlo con los datos devueltos por el controlador.
        Se asume que `controlador.listar_stock()` devuelve una lista de tuplas:
            (num_moto, num_motor)
        """
        for i in self.tree_stock.get_children():
            self.tree_stock.delete(i)
        for m in self.controlador.listar_stock():
            self.tree_stock.insert("", tk.END, values=m)

    def actualizar_ventas(self):
        """
        Refresca la tabla de ventas/pedidos.

        Limpia el Treeview y vuelve a cargarlo con los datos devueltos por el controlador.

        Se asume que `controlador.listar_ventas()` devuelve tuplas con formato:
            (id, pedido_num, num_moto, num_chasis, cantidad, comprador, darsena, fecha)

        La vista omite el `id` y muestra el resto de campos.
        """
        for i in self.tree_ventas.get_children():
            self.tree_ventas.delete(i)
        for v in self.controlador.listar_ventas():
            # v: (id, pedido_num, num_moto, num_chasis, cantidad, comprador, darsena, fecha)
            self.tree_ventas.insert("", tk.END, values=(v[1], v[2], v[3], v[4], v[5], v[6], v[7]))

    def vender(self):
        """
        Toma los datos del formulario e intenta generar un pedido/venta.

        Flujo:
        - Lee entradas del formulario.
        - Llama al controlador para crear el pedido.
        - Si ok: muestra un mensaje con el número de pedido y refresca stock/ventas.
        - Si error: muestra un messagebox con el detalle del error.
        """
        num_moto = self.num_moto.get()
        num_chasis = self.num_chasis.get()
        cantidad = self.cantidad.get()
        comprador = self.comprador.get()
        darsena = self.darsena.get()

        ok, info = self.controlador.crear_pedido(num_moto, num_chasis, cantidad, comprador, darsena)
        if ok:
            messagebox.showinfo("Pedido generado", f"Pedido: {info}")
            self.actualizar_stock()
            self.actualizar_ventas()
        else:
            messagebox.showerror("Error", info)