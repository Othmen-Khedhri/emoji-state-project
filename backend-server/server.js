const express = require('express');
const cors = require('cors');
const axios = require('axios'); // To call Flask
require('dotenv').config();

const connectDB = require('./db');
const JournalEntry = require('./models/JournalEntry');

// Init App
const app = express();
app.use(cors());
app.use(express.json());

// Connect to Database
connectDB();

// --- API ROUTES ---

// GET all journal entries
app.get('/api/journal', async (req, res) => {
  try {
    const entries = await JournalEntry.find().sort({ createdAt: -1 });
    res.json(entries);
  } catch (err) {
    res.status(500).json({ error: 'Server error' });
  }
});

// POST a new journal entry
app.post('/api/journal', async (req, res) => {
  try {
    const { text } = req.body;
    if (!text) {
      return res.status(400).json({ error: 'Missing "text" field' });
    }

    // 1. Call the Flask AI service
    const aiResponse = await axios.post(process.env.FLASK_API_URL, {
      text: text,
    });

    const { sentiment, score } = aiResponse.data;

    // 2. Create new entry with AI analysis
    const newEntry = new JournalEntry({
      text: text,
      sentiment: sentiment,
      sentimentScore: score,
    });

    // 3. Save to MongoDB
    await newEntry.save();

    res.status(201).json(newEntry);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Server error' });
  }
});

// --- Start Server ---
const PORT = process.env.PORT || 8080;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));