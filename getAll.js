const express = require("express");
const conectarDB = require("./db");
const Pedido = require("./modeloPedido");

const app = express();

// Middleware (buena práctica aunque no uses POST aquí)
app.use(express.json());

// Conectar a Mongo
conectarDB();

// GET ALL pedidos
app.get("/pedidos", async (req, res) => {
  try {
    const pedidos = await Pedido.find();
    console.log(pedidos);//
    res.json(pedidos); // 👈 esto está bien
  } catch (error) {
    res.status(500).json({ error: "Error al obtener pedidos" });
  }
});

// Levantar servidor
app.listen(4002, () => console.log("GET ALL 4002 🚀"));