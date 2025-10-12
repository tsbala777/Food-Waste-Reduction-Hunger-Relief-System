from flask import Blueprint, request, jsonify
import pandas as pd
import joblib
import os
from datetime import datetime

api_bp = Blueprint('api', __name__)

# File paths
DONATIONS_CSV = os.path.join('data', 'donations.csv')
NEEDS_CSV = os.path.join('data', 'needs.csv')
MODEL_PATH = os.path.join('model', 'priority_model.pkl')

# Load the trained model
try:
    priority_model = joblib.load(MODEL_PATH)
    print("Priority model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    priority_model = None

def predict_priority(people_count, urgency):
    """Predict priority score for a need"""
    if priority_model is None:
        # Fallback: simple priority calculation
        return round((people_count * urgency * 1.2), 2)
    
    try:
        # Check if model expects more features
        # The existing model might have been trained with different features
        # Try to predict with the features it expects
        try:
            # Try with 2 features first
            features = [[people_count, urgency]]
            priority_score = priority_model.predict(features)[0]
            return round(priority_score, 2)
        except:
            # If model expects 4 features, pad with defaults
            # Assuming: [people_count, urgency, avg_food_availability, location_density]
            features = [[people_count, urgency, 50.0, 0.5]]  # Default values for extra features
            priority_score = priority_model.predict(features)[0]
            return round(priority_score, 2)
    except Exception as e:
        print(f"Error predicting priority: {e}")
        # Fallback calculation
        return round((people_count * urgency * 1.2), 2)

@api_bp.route('/donations', methods=['GET'])
def get_donations():
    """GET all donations"""
    try:
        df = pd.read_csv(DONATIONS_CSV)
        donations = df.to_dict('records')
        return jsonify({
            'success': True,
            'data': donations,
            'count': len(donations)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/needs', methods=['GET'])
def get_needs():
    """GET all needs with priority scores"""
    try:
        df = pd.read_csv(NEEDS_CSV)
        
        # Calculate priority score for each need
        df['priority_score'] = df.apply(
            lambda row: predict_priority(row['people_count'], row['urgency']),
            axis=1
        )
        
        needs = df.to_dict('records')
        return jsonify({
            'success': True,
            'data': needs,
            'count': len(needs)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/donate', methods=['POST'])
def donate():
    """POST new donation"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['name', 'food_type', 'quantity_kg', 'lat', 'lon', 'freshness']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Load existing donations
        df = pd.read_csv(DONATIONS_CSV)
        
        # Generate new ID
        max_id = df['id'].str.extract(r'(\d+)').astype(int).max()[0]
        new_id = f'D{max_id + 1}'
        
        # Create new donation record
        new_donation = {
            'id': new_id,
            'timestamp': datetime.now().strftime('%Y-%m-%dT%H:%M'),
            'name': data['name'],
            'food_type': data['food_type'],
            'quantity_kg': float(data['quantity_kg']),
            'lat': float(data['lat']),
            'lon': float(data['lon']),
            'freshness': float(data['freshness'])
        }
        
        # Append to dataframe and save
        df = pd.concat([df, pd.DataFrame([new_donation])], ignore_index=True)
        df.to_csv(DONATIONS_CSV, index=False)
        
        return jsonify({
            'success': True,
            'message': 'Donation submitted successfully!',
            'data': new_donation
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/need', methods=['POST'])
def submit_need():
    """POST new need"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['org_name', 'need_description', 'people_count', 'urgency', 'lat', 'lon']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Load existing needs
        df = pd.read_csv(NEEDS_CSV)
        
        # Generate new ID
        max_id = df['id'].str.extract(r'(\d+)').astype(int).max()[0]
        new_id = f'N{max_id + 1}'
        
        # Create new need record
        new_need = {
            'id': new_id,
            'timestamp': datetime.now().strftime('%Y-%m-%dT%H:%M'),
            'org_name': data['org_name'],
            'need_description': data['need_description'],
            'people_count': int(data['people_count']),
            'urgency': int(data['urgency']),
            'lat': float(data['lat']),
            'lon': float(data['lon'])
        }
        
        # Calculate priority score
        priority_score = predict_priority(new_need['people_count'], new_need['urgency'])
        
        # Append to dataframe and save
        df = pd.concat([df, pd.DataFrame([new_need])], ignore_index=True)
        df.to_csv(NEEDS_CSV, index=False)
        
        new_need['priority_score'] = priority_score
        
        return jsonify({
            'success': True,
            'message': 'Need submitted successfully!',
            'data': new_need
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/match', methods=['GET'])
def match_donations():
    """GET donation allocation/matching"""
    try:
        # Load data
        donations_df = pd.read_csv(DONATIONS_CSV)
        needs_df = pd.read_csv(NEEDS_CSV)
        
        # Calculate priority scores
        needs_df['priority_score'] = needs_df.apply(
            lambda row: predict_priority(row['people_count'], row['urgency']),
            axis=1
        )
        
        # Sort needs by priority (descending)
        needs_df = needs_df.sort_values('priority_score', ascending=False)
        
        # Sort donations by freshness (descending)
        donations_df = donations_df.sort_values('freshness', ascending=False)
        
        matches = []
        allocated_donations = set()
        
        # Simple matching algorithm: high priority needs get fresh donations
        for _, need in needs_df.iterrows():
            need_type = need['need_description'].lower()
            
            for _, donation in donations_df.iterrows():
                if donation['id'] in allocated_donations:
                    continue
                
                # Match based on food type
                food_type = donation['food_type'].lower()
                if food_type in need_type or need_type in food_type or need_type == 'food for families':
                    matches.append({
                        'need_id': need['id'],
                        'need_org': need['org_name'],
                        'need_description': need['need_description'],
                        'people_count': int(need['people_count']),
                        'priority_score': float(need['priority_score']),
                        'donation_id': donation['id'],
                        'donor_name': donation['name'],
                        'food_type': donation['food_type'],
                        'quantity_kg': float(donation['quantity_kg']),
                        'freshness': float(donation['freshness'])
                    })
                    allocated_donations.add(donation['id'])
                    break
        
        return jsonify({
            'success': True,
            'data': matches,
            'total_matches': len(matches),
            'allocated_donations': len(allocated_donations),
            'total_donations': len(donations_df),
            'allocation_rate': f"{(len(allocated_donations)/len(donations_df)*100):.1f}%"
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """GET statistics for charts"""
    try:
        donations_df = pd.read_csv(DONATIONS_CSV)
        needs_df = pd.read_csv(NEEDS_CSV)
        
        # Donation statistics
        donation_stats = {
            'by_food_type': donations_df['food_type'].value_counts().to_dict(),
            'total_quantity': float(donations_df['quantity_kg'].sum()),
            'avg_freshness': float(donations_df['freshness'].mean()),
            'total_donations': len(donations_df)
        }
        
        # Need statistics
        need_stats = {
            'by_urgency': needs_df['urgency'].value_counts().sort_index().to_dict(),
            'by_organization': needs_df['org_name'].value_counts().to_dict(),
            'total_people': int(needs_df['people_count'].sum()),
            'total_needs': len(needs_df)
        }
        
        return jsonify({
            'success': True,
            'donations': donation_stats,
            'needs': need_stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
