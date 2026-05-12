import express from "express";
import mongoose from "mongoose";
import cors from "cors";
import dotenv from "dotenv";
dotenv.config();
import authRoutes from "./routes/auth.js";
import stylistRoutes from "./routes/stylist.js";

const app = express();
const MONGO_URI = process.env.MONGO_URI;
const PORT = Number(process.env.PORT) || 5000;

if (!MONGO_URI) {
  console.error("MONGO_URI is missing. Set it in Backend/.env");
  process.exit(1);
}

app.use(cors());
app.use(express.json());

app.use("/api/auth", authRoutes);
app.use("/api/stylist", stylistRoutes);

mongoose
  .connect(MONGO_URI)
  .then(() => console.log("MongoDB connected"))
  .catch((err) => console.error(err));

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
