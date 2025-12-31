# Process Flow Diagrams

## System Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                          │
│            (Streamlit Web Application)                      │
└─────────────────┬───────────────────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
    ┌───▼────┐      ┌──────▼──────┐
    │ Sidebar│      │ Main Content │
    │ (Nav)  │      │  (Analysis)  │
    └───┬────┘      └──────┬───────┘
        │                  │
        └──────┬───────────┘
               │
        ┌──────▼────────────────────┐
        │   Session State Manager   │
        │   (History, Preferences)  │
        └──────┬────────────────────┘
               │
        ┌──────▼────────────────────────────────┐
        │        Service Layer                  │
        │  ┌────────┐  ┌────────┐  ┌────────┐ │
        │  │YouTube │  │ Reddit │  │ Twitter│ │
        │  │ Service│  │Service │  │Service │ │
        │  └────┬───┘  └───┬────┘  └───┬────┘ │
        │       │          │           │      │
        │  ┌────▼──────────▼───────────▼────┐ │
        │  │   Emotion Analyzer Service     │ │
        │  │  (ML Model Inference)          │ │
        │  └────┬───────────────────────────┘ │
        └───────┼────────────────────────────┘
                │
        ┌───────▼─────────────────────┐
        │   Utility Layer             │
        │ ┌──────────────────────────┐│
        │ │ Text Processing & Clean  ││
        │ │ Batch Processing         ││
        │ │ Visualization & Charts   ││
        │ │ Export (CSV, JSON, MD)   ││
        │ └──────────────────────────┘│
        └─────────────────────────────┘
```

## User Journey - Manual Text Analysis

```
    START
      │
      ▼
    ┌─────────────────────┐
    │ Open Application    │
    │ (main.py)           │
    └─────────┬───────────┘
              │
              ▼
    ┌─────────────────────┐
    │ Load & Cache        │
    │ Emotion Model       │
    │ (emotion_analyzer)  │
    └─────────┬───────────┘
              │
              ▼
    ┌─────────────────────────────┐
    │ Display Sidebar              │
    │ Select: Manual Text          │
    │ Configure: Settings          │
    └─────────┬───────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ Render Manual Text Page        │
    │ Display Input Area             │
    └─────────┬──────────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ User Enters Text               │
    │ Optional: Clean, Show Cleaned  │
    └─────────┬──────────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ Click "Analyze Text" Button    │
    └─────────┬──────────────────────┘
              │
       ┌──────┴──────┐
       │             │
       ▼             ▼
    VALID       INVALID
    TEXT        TEXT
      │           │
      │      Error: "Enter text"
      │       (Return to input)
      │
      ▼
    ┌────────────────────────────────┐
    │ Clean Text (if selected)       │
    │ - Remove URLs                  │
    │ - Remove mentions              │
    │ - Normalize whitespace         │
    └─────────┬──────────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ Send to Emotion Analyzer       │
    │ (ML Model Inference)           │
    └─────────┬──────────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ Get Emotion Scores             │
    │ {anger: 0.1, joy: 0.8, ...}   │
    └─────────┬──────────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ Display Results                │
    │ - Dominant emotion (metric)    │
    │ - Confidence (metric)          │
    │ - Bar chart                    │
    │ - Pie chart                    │
    │ - Stats table                  │
    └─────────┬──────────────────────┘
              │
              ▼
    ┌────────────────────────────────┐
    │ User Can:                      │
    │ - Export CSV                   │
    │ - Export JSON                  │
    │ - View Text Stats              │
    │ - Analyze Another Text         │
    └─────────┬──────────────────────┘
              │
              ▼
     END / REPEAT
```

## User Journey - YouTube Video Analysis

```
    START
      │
      ▼
    ┌─────────────────────────────────┐
    │ Select "YouTube Video" Page     │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Check: YouTube API Configured?  │
    └─────────┬───────────────────────┘
              │
       ┌──────┴──────────┐
       │                 │
    YES                  NO
      │                  │
      │                  ▼
      │            ⚠️  Warning: "API not configured"
      │                  │
      │                  ▼
      │                 END
      │
      ▼
    ┌─────────────────────────────────┐
    │ Enter Video URL or ID           │
    │ Set Max Comments (default: 100) │
    │ Set Options (clean, etc)        │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Click "Analyze Video"           │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Extract Video ID                │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ [YouTube API]                   │
    │ GET Video Metadata              │
    │ (title, channel, thumbnail)     │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ [YouTube API]                   │
    │ GET Comments (with pagination)  │
    │ (max: 1,000 comments)           │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Clean Comments (if selected)    │
    │ Filter empty texts              │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Batch Process Comments          │
    │ (Analyze emotions for each)     │
    │ Progress Bar: 0% → 100%         │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Aggregate Results               │
    │ (Average all emotions)          │
    └─────────┬───────────────────────┘
              │
              ▼
    ┌─────────────────────────────────┐
    │ Display:                        │
    │ - Video Thumbnail & Info        │
    │ - Emotion Metrics               │
    │ - Bar & Pie Charts              │
    └─────────┬───────────────────────┘
              │
              ▼
    END
```

## User Journey - Multi-Text Batch Analysis

```
    START
      │
      ▼
    ┌──────────────────────────────────┐
    │ Select Input Method              │
    │ ┌──────────────┐  ┌────────────┐ │
    │ │ Paste Text   │  │Upload File │ │
    │ │(1 per line)  │  │(txt format)│ │
    │ └──────────────┘  └────────────┘ │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Input Texts                      │
    │ (1, 10, 100, or 10,000 texts)   │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Configure Options                │
    │ - Clean texts? (default: Yes)    │
    │ - Max texts? (default: 100)      │
    │ - Batch size? (default: 32)      │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Click "Analyze All Texts"        │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Validate Input                   │
    │ - Not empty?                     │
    │ - Count > 0?                     │
    └──────────┬───────────────────────┘
               │
        ┌──────┴──────┐
        │             │
      VALID       INVALID
        │             │
        │      Error: "Enter texts"
        │             │
        │        (Return)
        │
        ▼
    ┌──────────────────────────────────┐
    │ Limit to Max Texts               │
    │ texts = texts[:max_texts]        │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Clean Texts (if selected)        │
    │ - Remove URLs, mentions, etc.    │
    │ - Filter empty texts             │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Chunk Into Batches               │
    │ (size = batch_size)              │
    │ Total Batches = N / batch_size   │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Process Batches (Loop)           │
    │ for each batch:                  │
    │  - Send to model                 │
    │  - Get emotions                  │
    │  - Update progress (0-100%)      │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Collect Results                  │
    │ emotions_list = [                │
    │   {anger: 0.1, joy: 0.8, ...},   │
    │   {anger: 0.3, joy: 0.4, ...},   │
    │   ...                            │
    │ ]                                │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Aggregate Results                │
    │ Overall emotions =               │
    │   Average(all emotions)          │
    └──────────┬───────────────────────┘
               │
               ▼
    ┌──────────────────────────────────┐
    │ Display Results                  │
    │ - Summary metrics                │
    │ - Aggregate charts               │
    │ - Individual results table       │
    │ - Export options                 │
    └──────────┬───────────────────────┘
               │
               ▼
    END
```

## Data Processing Pipeline

```
RAW TEXT INPUT
      │
      ▼
    ┌──────────────────────┐
    │ Text Cleaning        │
    │ ├─ Remove URLs       │
    │ ├─ Remove mentions   │
    │ ├─ Remove emails     │
    │ ├─ Remove emojis     │
    │ └─ Normalize spaces  │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │ Tokenization         │
    │ ├─ WordPiece tokens  │
    │ ├─ Max 512 tokens    │
    │ ├─ Padding           │
    │ └─ Truncation        │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │ Token Embedding      │
    │ ├─ Convert to IDs    │
    │ ├─ Position encoding │
    │ └─ Attention masks   │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │ Transformer Model    │
    │ ├─ Input: 768 dims   │
    │ ├─ Process layers    │
    │ └─ Output: 7 values  │
    └──────────┬───────────┘
               │
               ▼
    ┌──────────────────────┐
    │ Softmax Output       │
    │ ├─ Normalize scores  │
    │ ├─ Sum = 1.0         │
    │ └─ Range [0, 1]      │
    └──────────┬───────────┘
               │
               ▼
    EMOTION SCORES
    {
      anger: 0.05,
      disgust: 0.03,
      fear: 0.02,
      joy: 0.80,
      neutral: 0.06,
      sadness: 0.02,
      surprise: 0.02
    }
```

---

**Last Updated**: December 30, 2024
