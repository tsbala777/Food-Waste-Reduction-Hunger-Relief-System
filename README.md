# FoodLoop - Food Waste Reduction & Hunger Relief System

### Overview
A data-driven system built for **IBM Z Hackathon** that predicts high-demand food zones using machine learning and facilitates food redistribution via Flask API.

---

## Features
- Predicts **food demand zones** using ML  
- Provides REST API for data & prediction  
- Ready to deploy using **Docker**  
- Built with **IBM LinuxONE / IBM Z compatibility**

---

## Tech Stack
- Flask (Backend)
- Scikit-learn (ML)
- Pandas, NumPy
- Docker (Deployment)
- IBM LinuxONE (Cloud Infrastructure)

---

## Run Locally

```bash
# 1️⃣ Clone repo
git clone https://github.com/yourname/food-waste-relief.git
cd food-waste-relief

# 2️⃣ Create model
python app/model/train_model.py

# 3️⃣ Run Flask API
python app/main.py

OR using Docker:

docker-compose up --build
```
---

## Vision
This project aligns with UN SDG 2 - Zero Hunger, leveraging IBM Z’s secure, scalable cloud to minimize food waste and hunger simultaneously.
