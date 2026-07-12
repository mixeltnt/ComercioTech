const express = require("express");
const conectarDB = require("./db");
const Pedido = require("./modeloPedido");

const app = express();
const PORT = 4000;

app.use(express.json());

conectarDB();

function calcularTotal(productos = []) {
  return productos.reduce((sum, producto) => {
    return sum + (producto.precio || 0) * (producto.cantidad || 0);
  }, 0);
}

app.post("/pedidos", async (req, res) => {
  try {
    const existente = await Pedido.findOne({ idPedido: Number(req.body.idPedido) });

    if (existente) {
      return res.status(409).json({ error: "Ya existe un pedido con ese ID" });
    }

    const total = calcularTotal(req.body.productos);

    const nuevoPedido = new Pedido({
      ...req.body,
      total,
    });

    await nuevoPedido.save();
    res.status(201).json({ mensaje: "Pedido creado", pedido: nuevoPedido });
  } catch (error) {
    res.status(500).json({ error: "Error al crear el pedido" });
  }
});

app.get("/pedidos", async (req, res) => {
  try {
    const pedidos = await Pedido.find();
    res.json(pedidos);
  } catch (error) {
    res.status(500).json({ error: "Error al obtener pedidos" });
  }
});

app.get("/pedidos/:id", async (req, res) => {
  try {
    const pedido = await Pedido.findOne({ idPedido: Number(req.params.id) });

    if (!pedido) {
      return res.status(404).json({ error: "Pedido no encontrado" });
    }

    res.json(pedido);
  } catch (error) {
    res.status(500).json({ error: "Error al obtener el pedido" });
  }
});

app.put("/pedidos/:id", async (req, res) => {
  try {
    const total = calcularTotal(req.body.productos);

    const pedidoActualizado = await Pedido.findOneAndUpdate(
      { idPedido: Number(req.params.id) },
      { ...req.body, total },
      { new: true }
    );

    if (!pedidoActualizado) {
      return res.status(404).json({ error: "Pedido no encontrado" });
    }

    res.json({ mensaje: "Pedido actualizado", pedido: pedidoActualizado });
  } catch (error) {
    res.status(500).json({ error: "Error al actualizar el pedido" });
  }
});

app.delete("/pedidos/:id", async (req, res) => {
  try {
    const resultado = await Pedido.deleteOne({ idPedido: Number(req.params.id) });

    if (resultado.deletedCount === 0) {
      return res.status(404).json({ error: "Pedido no encontrado" });
    }

    res.json({ mensaje: "Pedido eliminado" });
  } catch (error) {
    res.status(500).json({ error: "Error al eliminar el pedido" });
  }
});

app.listen(PORT, () => {
  console.log("Servidor ComercioTech corriendo");
  console.log(`POST   http://localhost:${PORT}/pedidos`);
  console.log(`GET    http://localhost:${PORT}/pedidos`);
  console.log(`GET    http://localhost:${PORT}/pedidos/:id`);
  console.log(`PUT    http://localhost:${PORT}/pedidos/:id`);
  console.log(`DELETE http://localhost:${PORT}/pedidos/:id`);
});
