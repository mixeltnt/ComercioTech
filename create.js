const express = require("express");
const conectarDB = require("./db");
const Pedido = require("./modeloPedido");

const app = express();
app.use(express.json());
conectarDB();

app.post("/pedidos", async (req, res) => {
  try {
    const productos = req.body.productos;

    const total = productos.reduce(
      (sum, p) => sum + p.precio * p.cantidad,
      0
    );

    const nuevoPedido = new Pedido({
      ...req.body,
      total
    });

    await nuevoPedido.save();
    res.send("Pedido creado");
  } catch (error) {
    res.status(500).send(error);
  }
});

app.listen(4001, () => console.log("CREATE 4001"));