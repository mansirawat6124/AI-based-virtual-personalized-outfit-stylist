import express from "express";
import { verifyToken } from "../middleware/auth.js";
import axios from "axios";

const router = express.Router();

router.post("/recommend", verifyToken, async (req, res) => {
  try {
    const { category } = req.body;

    const outfits = {
      Casual: ["oversized t-shirt", "ripped jeans", "white sneakers"],
      Office: ["formal shirt", "blazer", "leather shoes"],
      Party: ["black blazer", "luxury watch", "party outfit"],
      Vacation: ["hoodie", "cargo pants", "sneakers"]
    };

    const selected = outfits[category] || outfits.Casual;

    const results = [];

    for (let item of selected) {
      const response = await axios.get(
        "https://api.unsplash.com/search/photos",
        {
          params: {
            query: item + " fashion",
            per_page: 1
          },
          headers: {
            Authorization: `Client-ID ${process.env.UNSPLASH_KEY}`
          }
        }
      );

      const photo = response.data.results[0];

      results.push({
        title: item,
        image: photo?.urls?.regular || ""
      });
    }

    res.json({ result: results });

  } catch (error) {
    console.error("UNSPLASH ERROR:", error.response?.data || error.message);
    res.status(500).json({ error: "Image fetch failed" });
  }
});

export default router;
