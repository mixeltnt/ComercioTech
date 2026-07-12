app.delete("/pedidos/:id", async (req, res) => {
  await Pedido.deleteOne({ idPedido: req.params.id });
  res.send("Eliminado");
});