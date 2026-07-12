app.get("/pedidos/:id", async (req, res) => {
  const pedido = await Pedido.findOne({ idPedido: req.params.id });
  res.json(pedido);
}); 