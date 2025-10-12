from flask import Flask, render_template, redirect, url_for
from flask_login import LoginManager, login_required, current_user
from api_routes import api_bp
from auth_routes import auth_bp, role_required
from models import db, User, init_db
import pandas as pd
import folium
import os

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///foodrelief.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
init_db(app)

# Setup Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please login to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register blueprints
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/auth')

@app.route('/')
def home():
    """Home page - redirect to dashboard if logged in, else show landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))
    return render_template('landing.html')

@app.route('/admin')
@login_required
@role_required('admin')
def admin_dashboard():
    """Admin dashboard - view all donations, needs, charts, matches"""
    return render_template('admin.html', user=current_user)

@app.route('/donor')
@login_required
@role_required('donor')
def user_dashboard():
    """Donor dashboard - submit donations, view submitted donations"""
    return render_template('user.html', user=current_user)

@app.route('/ngo')
@login_required
@role_required('ngo')
def ngo_dashboard():
    """NGO dashboard - submit needs, view needs with priority scores"""
    return render_template('ngo.html', user=current_user)

@app.route('/donations')
def donations_page():
    """View donations page"""
    return render_template('donations.html')

@app.route('/needs')
def needs_page():
    """View needs page"""
    return render_template('needs.html')

@app.route('/charts')
def charts_page():
    """View charts and statistics"""
    return render_template('charts.html')

@app.route('/heatmap')
def heatmap_page():
    """View priority heatmap"""
    return render_template('heatmap.html')

@app.route('/admin/heatmap')
def admin_heatmap():
    """Generate priority heatmap for admin"""
    return generate_heatmap()

@app.route('/ngo/heatmap')
def ngo_heatmap():
    """Generate priority heatmap for NGO"""
    return generate_heatmap()

def generate_heatmap():
    """Generate folium heatmap with priority scores"""
    try:
        from api_routes import predict_priority
        
        needs_df = pd.read_csv(os.path.join('data', 'needs.csv'))
        
        # Calculate priority scores
        needs_df['priority_score'] = needs_df.apply(
            lambda row: predict_priority(row['people_count'], row['urgency']),
            axis=1
        )
        
        # Center map on Bangalore
        center_lat = needs_df['lat'].mean()
        center_lon = needs_df['lon'].mean()
        
        # Create map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=12,
            tiles='OpenStreetMap'
        )
        
        # Add markers for each need with priority score
        for _, row in needs_df.iterrows():
            # Color code by priority
            if row['priority_score'] > 200:
                color = 'red'
            elif row['priority_score'] > 100:
                color = 'orange'
            else:
                color = 'green'
            
            popup_html = f"""
            <div style="font-family: Arial; width: 200px;">
                <h4 style="margin: 0; color: {color};">{row['org_name']}</h4>
                <p style="margin: 5px 0;"><b>Need:</b> {row['need_description']}</p>
                <p style="margin: 5px 0;"><b>People:</b> {row['people_count']}</p>
                <p style="margin: 5px 0;"><b>Urgency:</b> {row['urgency']}/3</p>
                <p style="margin: 5px 0;"><b>Priority Score:</b> {row['priority_score']:.2f}</p>
            </div>
            """
            
            folium.CircleMarker(
                location=[row['lat'], row['lon']],
                radius=row['priority_score'] / 20,  # Size based on priority
                popup=folium.Popup(popup_html, max_width=250),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.6,
                weight=2
            ).add_to(m)
        
        # Add legend
        legend_html = """
        <div style="position: fixed; 
                    top: 10px; right: 10px; 
                    background-color: white; 
                    padding: 10px; 
                    border: 2px solid grey; 
                    border-radius: 5px;
                    z-index: 9999;
                    font-size: 14px;">
            <h4 style="margin: 0 0 10px 0;">Priority Level</h4>
            <p style="margin: 5px 0;"><span style="color: red;">●</span> High (>200)</p>
            <p style="margin: 5px 0;"><span style="color: orange;">●</span> Medium (100-200)</p>
            <p style="margin: 5px 0;"><span style="color: green;">●</span> Low (<100)</p>
        </div>
        """
        m.get_root().html.add_child(folium.Element(legend_html))
        
        return m._repr_html_()
        
    except Exception as e:
        return f"<h2>Error generating heatmap: {str(e)}</h2>"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
