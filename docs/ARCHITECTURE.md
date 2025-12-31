# System Architecture

## Comprehensive Architecture Documentation

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      USER INTERFACE                          │
│                    (Streamlit Dashboard)                     │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                   PRESENTATION LAYER                         │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │   Sidebar   │  │ Page Router  │  │  Visualization   │  │
│  │ Navigation  │  │   Component  │  │    Components    │  │
│  └─────────────┘  └──────────────┘  └──────────────────┘  │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                      │
│  ┌────────────────┐  ┌───────────────┐  ┌──────────────┐  │
│  │ State Manager  │  │  Batch        │  │   Export     │  │
│  │                │  │  Processor    │  │   Utilities  │  │
│  └────────────────┘  └───────────────┘  └──────────────┘  │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                     SERVICE LAYER                            │
│  ┌────────────────┐  ┌───────────────┐  ┌──────────────┐  │
│  │ Emotion        │  │  YouTube      │  │   Reddit     │  │
│  │ Analyzer       │  │  Service      │  │   Service    │  │
│  └────────────────┘  └───────────────┘  └──────────────┘  │
│  ┌────────────────┐  ┌───────────────┐                    │
│  │ Twitter        │  │  Text         │                    │
│  │ Service        │  │  Processor    │                    │
│  └────────────────┘  └───────────────┘                    │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│                      DATA LAYER                              │
│  ┌────────────────┐  ┌───────────────┐  ┌──────────────┐  │
│  │ YouTube API    │  │  Reddit API   │  │ Twitter API  │  │
│  │     v3         │  │    (PRAW)     │  │     v2       │  │
│  └────────────────┘  └───────────────┘  └──────────────┘  │
│  ┌────────────────┐                                        │
│  │  ML Model      │                                        │
│  │  (HuggingFace) │                                        │
│  └────────────────┘                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Component Details

### 2.1 Presentation Layer

**Components**:
- `main.py`: Application entry point and routing
- `sidebar.py`: Navigation and system status
- `pages/*.py`: Individual platform pages

**Responsibilities**:
- User input handling
- Data visualization
- Progress indication
- Export triggers

### 2.2 Business Logic Layer

**Components**:
- `session_state.py`: Streamlit state management
- `batch_processor.py`: Bulk data processing
- `export_utils.py`: Data export formatting

**Responsibilities**:
- Data transformation
- State persistence
- Business rules enforcement
- Report generation

### 2.3 Service Layer

**Components**:
- `emotion_analyzer.py`: ML inference service
- `youtube_service.py`: YouTube API wrapper
- `reddit_service.py`: Reddit API wrapper
- `twitter_service.py`: Twitter API wrapper
- `text_processor.py`: Text preprocessing

**Responsibilities**:
- API communication
- Model inference
- Data cleaning
- Error handling

### 2.4 Data Layer

**External Services**:
- YouTube Data API v3
- Reddit API (PRAW)
- Twitter API v2
- HuggingFace Model Hub

---

## 3. Data Flow Diagrams

### 3.1 YouTube Video Analysis Flow

```
User Input (Video URL)
    ↓
Extract Video ID
    ↓
Fetch Video Metadata
    ↓
Fetch Comments (paginated)
    ↓
Clean & Preprocess Text
    ↓
Batch Emotion Analysis
    ↓
Aggregate Results
    ↓
Generate Visualizations
    ↓
Display & Export Options
```

### 3.2 Batch Processing Flow

```
Input: List of Texts
    ↓
Text Cleaning Pipeline
    ↓
Deduplication
    ↓
Filter Short Texts
    ↓
Split into Batches (size=32)
    ↓
For Each Batch:
│   ↓
│   Tokenize
│   ↓
│   Model Inference
│   ↓
│   Extract Predictions
│   ↓
│   Update Progress
    ↓
Combine Results
    ↓
Create DataFrame
    ↓
Calculate Statistics
    ↓
Return Results
```

---

## 4. Design Patterns

### 4.1 Singleton Pattern
- **Component**: EmotionAnalyzer
- **Rationale**: Single model instance across app
- **Implementation**: Module-level instance with getter function

### 4.2 Service Layer Pattern
- **Components**: All `*_service.py` modules
- **Rationale**: Abstraction of external APIs
- **Benefits**: Testability, maintainability, extensibility

### 4.3 Strategy Pattern
- **Component**: Text cleaning pipeline
- **Rationale**: Configurable preprocessing steps
- **Implementation**: Boolean flags control pipeline stages

### 4.4 Observer Pattern
- **Component**: Progress callbacks
- **Rationale**: Async progress updates during long operations
- **Implementation**: Callback functions passed to services

---

## 5. Security Architecture

### 5.1 API Key Management
- Stored in `.env` file (not version controlled)
- Loaded via `python-dotenv`
- Never exposed in logs or UI
- Validated at startup

### 5.2 Data Privacy
- No user authentication required
- Public data only accessed
- No data persistence to disk
- Memory-only processing

### 5.3 Input Validation
- URL format validation
- Text length constraints
- API response validation
- Error handling at all layers

---

## 6. Performance Optimization

### 6.1 Model Optimization
- **Caching**: Model loaded once, cached in memory
- **Batch Processing**: 32 texts per forward pass
- **GPU Acceleration**: Automatic CUDA detection
- **Mixed Precision**: FP16 when available

### 6.2 API Optimization
- **Pagination**: Efficient data fetching
- **Rate Limiting**: Respect API quotas
- **Connection Pooling**: Reuse HTTP connections
- **Error Retry**: Exponential backoff

### 6.3 UI Optimization
- **Lazy Loading**: Components render on demand
- **Progress Indicators**: Async feedback
- **Data Streaming**: Process and display incrementally
- **State Management**: Efficient session state

---

## 7. Scalability Considerations

### 7.1 Horizontal Scalability
- **Stateless Design**: Each request independent
- **Cloud Deployment**: Can deploy on Streamlit Cloud, AWS, Azure
- **Load Balancing**: Multiple instances supported

### 7.2 Vertical Scalability
- **Batch Size**: Configurable based on hardware
- **Memory Management**: Chunked processing for large datasets
- **GPU Utilization**: Scales with available VRAM

---

## 8. Error Handling Strategy

### 8.1 Error Categories
1. **Network Errors**: API timeouts, connection failures
2. **Authentication Errors**: Invalid API keys
3. **Rate Limit Errors**: Quota exceeded
4. **Data Errors**: Invalid input, parsing failures
5. **Model Errors**: Inference failures

### 8.2 Error Handling Approach
- Try-except blocks at all external boundaries
- User-friendly error messages
- Detailed logging for debugging
- Graceful degradation

---

## 9. Testing Strategy

### 9.1 Unit Tests
- Individual service functions
- Preprocessing utilities
- Data transformation logic

### 9.2 Integration Tests
- API connectivity
- End-to-end workflows
- Model inference pipeline

### 9.3 UI Tests
- Page rendering
- User interactions
- Data visualization

---

## 10. Deployment Architecture

### 10.1 Local Deployment
```
Python Environment
    ↓
Install Dependencies
    ↓
Configure .env
    ↓
Run Streamlit Server
    ↓
Access on localhost:8501
```

### 10.2 Cloud Deployment (Streamlit Cloud)
```
GitHub Repository
    ↓
Connect to Streamlit Cloud
    ↓
Configure Secrets (API keys)
    ↓
Auto-deploy on push
    ↓
Access via public URL
```

### 10.3 Docker Deployment
```
Dockerfile
    ↓
Build Image
    ↓
Configure Environment Variables
    ↓
Run Container
    ↓
Expose Port 8501
```

---

## 11. Technology Justification

| Technology | Justification |
|-----------|---------------|
| **Streamlit** | Rapid dashboard development, Python-native |
| **PyTorch** | Industry-standard deep learning framework |
| **HuggingFace** | Largest model repository, easy integration |
| **Plotly** | Interactive visualizations, professional charts |
| **PRAW** | Official Reddit API wrapper |
| **Tweepy** | Comprehensive Twitter API support |

---

## 12. Future Architecture Enhancements

1. **Microservices**: Split into independent services
2. **Message Queue**: Async processing with Celery/RabbitMQ
3. **Database**: PostgreSQL for persistent storage
4. **Caching Layer**: Redis for API response caching
5. **API Gateway**: Unified API endpoint management
6. **Container Orchestration**: Kubernetes for scaling
7. **Monitoring**: Prometheus + Grafana for metrics
8. **Logging**: ELK stack for centralized logging

---

## Conclusion

The architecture is designed for modularity, scalability, and maintainability. Each layer has clear responsibilities, and the design patterns ensure code quality and extensibility for future enhancements.