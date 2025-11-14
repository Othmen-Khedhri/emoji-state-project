const mongoose = require('mongoose');
const Schema = mongoose.Schema;

const JournalEntrySchema = new Schema({
  text: {
    type: String,
    required: true,
  },
  sentiment: {
    type: String,
    required: true,
  },
  sentimentScore: {
    type: Number,
    required: true,
  },
  createdAt: {
    type: Date,
    default: Date.now,
  },
});

module.exports = mongoose.model('JournalEntry', JournalEntrySchema);