import express from "express";
import bcrypt from "bcryptjs";
import jwt from "jsonwebtoken";
import User from "../models/User.js";

const router = express.Router();

const getJwtSecret = () => process.env.JWT_SECRET?.trim();
router.post("/signup", async (req, res) => {
  const { name, email, password } = req.body;

  try {
    const userExists = await User.findOne({ email });
    if (userExists)
      return res.status(400).json({ message: "User already exists" });

    const hashedPassword = await bcrypt.hash(password, 10);

    const user = await User.create({
      name,
      email,
      password: hashedPassword
    });

    const jwtSecret = getJwtSecret();
    if (!jwtSecret) {
      return res.status(500).json({ message: "Server config error: JWT_SECRET missing" });
    }

    const token = jwt.sign({ id: user._id }, jwtSecret, {
      expiresIn: "1d"
    });

    res.status(201).json({ user, token });
  } catch (err) {
    res.status(500).json({ message: "Signup failed" });
  }
});
router.post("/login", async (req, res) => {
  const { email, password } = req.body;

  try {
    const user = await User.findOne({ email });
    if (!user)
      return res.status(404).json({ message: "User not found" });

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch)
      return res.status(400).json({ message: "Invalid credentials" });

    const jwtSecret = getJwtSecret();
    if (!jwtSecret) {
      return res.status(500).json({ message: "Server config error: JWT_SECRET missing" });
    }

    const token = jwt.sign({ id: user._id }, jwtSecret, {
      expiresIn: "1d"
    });

    res.status(200).json({ user, token });
  } catch (err) {
    res.status(500).json({ message: "Login failed" });
  }
});

export default router;
