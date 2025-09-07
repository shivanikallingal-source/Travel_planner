from flask import Flask, request, render_template, jsonify
from destination_data import destination_info
from indian_destinations import indian_destinations
from datetime import datetime
import requests

app = Flask(__name__)

# Combine international and Indian destinations
all_destinations = {**destination_info, **indian_destinations}

def get_weather_forecast(city):
    # This would normally use a real weather API
    # For demo purposes, returning mock data
    return {
        'temperature': '25°C',
        'condition': 'Sunny',
        'forecast': [
            {'date': '2025-09-08', 'temp': '24°C', 'condition': 'Partly Cloudy'},
            {'date': '2025-09-09', 'temp': '26°C', 'condition': 'Sunny'},
            {'date': '2025-09-10', 'temp': '23°C', 'condition': 'Light Rain'}
        ]
    }

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        departure = request.form['departure']
        destination = request.form['destination']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        people = request.form['people']
        budget_category = request.form.get('budget_category', 'mid_range')
        
        # Get destination information
        dest_info = all_destinations.get(destination, {})
        
        # Get weather forecast
        weather = get_weather_forecast(destination)
        
        # Calculate total budget
        if dest_info.get('daily_budget'):
            daily_cost_str = dest_info['daily_budget'][budget_category].split('-')[0]
            # Remove currency symbol and any whitespace
            daily_cost_str = ''.join(c for c in daily_cost_str if c.isdigit())
            try:
                daily_cost = float(daily_cost_str)
                total_budget = daily_cost * int(people) * (
                    (datetime.strptime(end_date, '%Y-%m-%d') - 
                     datetime.strptime(start_date, '%Y-%m-%d')).days + 1
                )
            except (ValueError, TypeError):
                total_budget = 0
        else:
            total_budget = 0
        
        trip_info = {
            'departure': departure,
            'destination': destination,
            'start_date': start_date,
            'end_date': end_date,
            'people': people,
            'info': dest_info,
            'weather': weather,
            'total_budget': total_budget,
            'budget_category': budget_category
        }
        
        return render_template('planner_modern.html', 
                            destinations=sorted(all_destinations.keys()),
                            trip=trip_info,
                            show_results=True)
    
    return render_template('planner_modern.html', 
                         destinations=sorted(all_destinations.keys()),
                         show_results=False)

@app.route('/api/destination/<city>')
def get_destination_info(city):
    """API endpoint to get destination details"""
    return jsonify(all_destinations.get(city, {'error': 'City not found'}))

if __name__ == '__main__':
    app.run(debug=True)
