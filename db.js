const mongoose = require("mongoose");

const uri = "mongodb+srv://mixeltnt_db_user:mixeltnt2012@cluster0.nprlwps.mongodb.net/comerciotech?retryWrites=true&w=majority";
const conectarDB = async () => {
  try {
    await mongoose.connect(uri);
    console.log("MongoDB conectado ✅");
  } catch (error) {
    console.log("Error de conexión ❌", error);
  }
};

module.exports = conectarDB;