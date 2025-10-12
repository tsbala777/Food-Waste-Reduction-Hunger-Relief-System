# 🍲 Food Waste Reduction & Hunger Relief System

A comprehensive Flask web application that connects food donors with organizations helping people in need, using machine learning to prioritize distribution.

## 🌟 Features

### Admin Dashboard
- View all donations and needs
- Interactive charts and statistics (Chart.js)
- Priority heatmap visualization (Folium)
- Smart donation-to-need matching algorithm
- Real-time analytics

### Donor Portal
- Submit food donations via intuitive form
- View donation history
- Track donation status
- Bootstrap 5 responsive design

### NGO Portal
- Submit need requests
- View needs with AI-predicted priority scores
- Priority heatmap for needs distribution
- Sort by priority levels

## 🏗️ Project Structure

```
Food-Waste-Reduction-Hunger-Relief-System/
├── app.py                      # Main Flask application
├── api_routes.py               # API endpoints (Blueprint)
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation
├── data/
│   ├── donations.csv          # Donations dataset
│   └── needs.csv              # Needs dataset
├── model/
│   └── priority_model.pkl     # Trained ML model (RandomForest)
├── templates/
│   ├── index.html             # Home/Role selection page
│   ├── admin.html             # Admin dashboard
│   ├── user.html              # Donor dashboard
│   ├── ngo.html               # NGO dashboard
│   ├── donations.html         # Donations view
│   ├── needs.html             # Needs view
│   ├── charts.html            # Charts view
│   └── heatmap.html           # Heatmap view
└── static/
    ├── css/
    │   └── style.css          # Custom styles
    └── js/
        └── utils.js           # Utility functions
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/Food-Waste-Reduction-Hunger-Relief-System.git
   cd Food-Waste-Reduction-Hunger-Relief-System
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/donations` | Get all donations |
| GET | `/api/needs` | Get all needs with priority scores |
| POST | `/api/donate` | Submit new donation |
| POST | `/api/need` | Submit new need |
| GET | `/api/match` | Get donation-to-need matches |
| GET | `/api/statistics` | Get statistics for charts |

### Example API Usage

**Submit a Donation:**
```bash
curl -X POST http://localhost:5000/api/donate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "food_type": "Vegetables",
    "quantity_kg": 25.5,
    "lat": 12.9716,
    "lon": 77.5946,
    "freshness": 0.85
  }'
```

**Submit a Need:**
```bash
curl -X POST http://localhost:5000/api/need \
  -H "Content-Type: application/json" \
  -d '{
    "org_name": "Care Foundation",
    "need_description": "Rice",
    "people_count": 100,
    "urgency": 3,
    "lat": 12.9716,
    "lon": 77.5946
  }'
```

## 🤖 Machine Learning Model

The system uses a **RandomForestClassifier** (`priority_model.pkl`) to predict priority scores for needs based on:
- Number of people affected
- Urgency level (1-3)

The model is loaded at startup and used to calculate priority scores for each need request.

## 📈 Data Schema

### Donations (donations.csv)
| Column | Type | Description |
|--------|------|-------------|
| id | String | Unique donation ID |
| timestamp | DateTime | Donation timestamp |
| name | String | Donor name |
| food_type | String | Type of food |
| quantity_kg | Float | Quantity in kilograms |
| lat | Float | Latitude |
| lon | Float | Longitude |
| freshness | Float | Freshness score (0-1) |

### Needs (needs.csv)
| Column | Type | Description |
|--------|------|-------------|
| id | String | Unique need ID |
| timestamp | DateTime | Need timestamp |
| org_name | String | Organization name |
| need_description | String | Description of need |
| people_count | Integer | Number of people |
| urgency | Integer | Urgency level (1-3) |
| lat | Float | Latitude |
| lon | Float | Longitude |

## 🎨 Technologies Used

- **Backend:** Flask 3.0, Python 3.8+
- **Frontend:** Bootstrap 5, Chart.js, Folium
- **Data:** Pandas, NumPy
- **ML:** Scikit-learn, Joblib
- **Mapping:** Folium (OpenStreetMap)
- **Charts:** Chart.js

## 🔒 Production Deployment

For production deployment with Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 👥 Authors

- Your Name - Initial work

## 🙏 Acknowledgments

- Sample data generated for Bangalore region
- ML model trained on synthetic data
- Bootstrap for responsive design
- Chart.js for data visualization
- Folium for interactive maps

---

**Made with ❤️ for reducing food waste and fighting hunger**
A data-driven system built for **IBM Z Hackathon** that predicts high-demand food zones using machine learning and facilitates food redistribution via Flask API.
