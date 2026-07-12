const mongoose = require("mongoose");

const productoSchema = new mongoose.Schema({
  nombre: String,
  precio: Number,
  cantidad: Number
});

const pedidoSchema = new mongoose.Schema({
  idPedido: Number,
  cliente: {
    rut: String,
    nombre: String
  },
  productos: [productoSchema],
  total: Number,
  estado: String
});

module.exports = mongoose.model("Pedido", pedidoSchema);