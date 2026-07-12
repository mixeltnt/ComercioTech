app.put("/pedidos/:id", async (req, res) => {
  const productos = req.body.productos;

  const total = productos.reduce(
    (sum, p) => sum + p.precio * p.cantidad,
    0
  );

  await Pedido.updateOne(
    { idPedido: req.params.id },
    { ...req.body, total }
  );

  res.send("Actualizado");
});