import streamlit as st
import pandas as pd
import requests
import numpy as np
from typing import Dict, Any, List
import random

# ---------------------------
# Page Configuration
# ---------------------------
st.set_page_config(
    page_title="Ai Health Diet Recommender",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------
# Custom CSS for Styling
# ---------------------------
st.markdown("""
<style>
/* General Body and Font Styles */
body {
    font-family: 'Inter', sans-serif;
}

/* Main title */
.stApp > header {
    background-color: transparent;
}

/* Card layout for meals */
.meal-card {
    background-color: #FFFFFF;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    transition: all 0.3s ease-in-out;
    border: 1px solid #E0E0E0;
}

.meal-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 20px rgba(0,0,0,0.12);
}

.meal-card img {
    border-radius: 10px;
    object-fit: cover;
    width: 100%;
    height: 200px;
}

.meal-title {
    font-size: 1.5em;
    font-weight: 700;
    color: #333;
    margin-top: 15px;
    margin-bottom: 10px;
}

.nutrition-info {
    font-size: 1em;
    line-height: 1.8;
    color: #555;
}

/* KPI Metric Styling */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

/* Style for Streamlit buttons */
div.stButton > button {
    background-color: #4CAF50;
    color: white;
    border-radius: 10px;
    padding: 12px 24px;
    border: none;
    font-weight: bold;
    width: 100%;
    transition: background-color 0.2s;
}

div.stButton > button:hover {
    background-color: #45a049;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Meal Database
# ---------------------------
MEALS_DATABASE = {
    'breakfast': [
        {'name': 'Protein-Packed Oatmeal', 'calories': 320, 'protein': 18, 'carbs': 45, 'fats': 8, 'image': 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Avocado Toast with Eggs', 'calories': 380, 'protein': 20, 'carbs': 35, 'fats': 22, 'image': 'https://images.pexels.com/photos/566566/pexels-photo-566566.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Berry Smoothie Bowl', 'calories': 280, 'protein': 15, 'carbs': 52, 'fats': 6, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Greek Yogurt Parfait', 'calories': 250, 'protein': 20, 'carbs': 30, 'fats': 8, 'image': 'https://images.pexels.com/photos/1854652/pexels-photo-1854652.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Whole Grain Pancakes', 'calories': 350, 'protein': 12, 'carbs': 55, 'fats': 10, 'image': 'https://images.pexels.com/photos/376464/pexels-photo-376464.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Chia Seed Pudding', 'calories': 290, 'protein': 10, 'carbs': 25, 'fats': 18, 'image': 'https://images.pexels.com/photos/1099680/pexels-photo-1099680.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Breakfast Burrito', 'calories': 420, 'protein': 25, 'carbs': 40, 'fats': 20, 'image': 'https://images.pexels.com/photos/461198/pexels-photo-461198.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Quinoa Breakfast Bowl', 'calories': 340, 'protein': 14, 'carbs': 50, 'fats': 12, 'image': 'https://images.pexels.com/photos/1640774/pexels-photo-1640774.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'French Toast', 'calories': 380, 'protein': 16, 'carbs': 48, 'fats': 15, 'image': 'https://images.pexels.com/photos/1099680/pexels-photo-1099680.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Protein Smoothie', 'calories': 300, 'protein': 25, 'carbs': 35, 'fats': 8, 'image': 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Overnight Oats', 'calories': 280, 'protein': 12, 'carbs': 45, 'fats': 8, 'image': 'https://images.pexels.com/photos/566566/pexels-photo-566566.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Breakfast Muffins', 'calories': 260, 'protein': 8, 'carbs': 40, 'fats': 9, 'image': 'https://images.pexels.com/photos/376464/pexels-photo-376464.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Breakfast Wrap', 'calories': 350, 'protein': 18, 'carbs': 35, 'fats': 16, 'image': 'https://images.pexels.com/photos/461198/pexels-photo-461198.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Acai Bowl', 'calories': 320, 'protein': 8, 'carbs': 55, 'fats': 12, 'image': 'https://images.pexels.com/photos/1640774/pexels-photo-1640774.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Breakfast Quinoa Salad', 'calories': 310, 'protein': 12, 'carbs': 45, 'fats': 10, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'}
    ],
    'lunch': [
        {'name': 'Grilled Chicken Salad', 'calories': 420, 'protein': 35, 'carbs': 25, 'fats': 20, 'image': 'https://images.pexels.com/photos/1059905/pexels-photo-1059905.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Quinoa Buddha Bowl', 'calories': 450, 'protein': 18, 'carbs': 65, 'fats': 15, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Mediterranean Wrap', 'calories': 390, 'protein': 22, 'carbs': 45, 'fats': 16, 'image': 'https://images.pexels.com/photos/461198/pexels-photo-461198.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Turkey and Avocado Sandwich', 'calories': 380, 'protein': 28, 'carbs': 35, 'fats': 18, 'image': 'https://images.pexels.com/photos/1603901/pexels-photo-1603901.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Asian Chicken Stir-fry', 'calories': 410, 'protein': 30, 'carbs': 40, 'fats': 15, 'image': 'https://images.pexels.com/photos/2347311/pexels-photo-2347311.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Tuna Salad Bowl', 'calories': 350, 'protein': 32, 'carbs': 20, 'fats': 18, 'image': 'https://images.pexels.com/photos/1059905/pexels-photo-1059905.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Veggie Burger', 'calories': 360, 'protein': 20, 'carbs': 45, 'fats': 12, 'image': 'https://images.pexels.com/photos/1603901/pexels-photo-1603901.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Chicken Caesar Salad', 'calories': 400, 'protein': 33, 'carbs': 15, 'fats': 25, 'image': 'https://images.pexels.com/photos/1059905/pexels-photo-1059905.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Lentil Soup', 'calories': 320, 'protein': 18, 'carbs': 50, 'fats': 8, 'image': 'https://images.pexels.com/photos/539451/pexels-photo-539451.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Salmon Poke Bowl', 'calories': 480, 'protein': 35, 'carbs': 45, 'fats': 20, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Greek Salad with Chicken', 'calories': 430, 'protein': 30, 'carbs': 20, 'fats': 25, 'image': 'https://images.pexels.com/photos/1059905/pexels-photo-1059905.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Chicken Quesadilla', 'calories': 420, 'protein': 28, 'carbs': 35, 'fats': 22, 'image': 'https://images.pexels.com/photos/461198/pexels-photo-461198.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Stuffed Bell Peppers', 'calories': 350, 'protein': 25, 'carbs': 35, 'fats': 12, 'image': 'https://images.pexels.com/photos/2347311/pexels-photo-2347311.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Chicken Noodle Soup', 'calories': 300, 'protein': 22, 'carbs': 35, 'fats': 8, 'image': 'https://images.pexels.com/photos/539451/pexels-photo-539451.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Caprese Salad', 'calories': 320, 'protein': 18, 'carbs': 15, 'fats': 22, 'image': 'https://images.pexels.com/photos/1059905/pexels-photo-1059905.jpeg?auto=compress&cs=tinysrgb&w=400'}
    ],
    'dinner': [
        {'name': 'Baked Salmon with Vegetables', 'calories': 480, 'protein': 40, 'carbs': 30, 'fats': 24, 'image': 'https://images.pexels.com/photos/1516415/pexels-photo-1516415.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Lean Beef Stir-fry', 'calories': 440, 'protein': 32, 'carbs': 35, 'fats': 20, 'image': 'https://images.pexels.com/photos/2347311/pexels-photo-2347311.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Vegetarian Lentil Curry', 'calories': 380, 'protein': 20, 'carbs': 55, 'fats': 12, 'image': 'https://images.pexels.com/photos/2474661/pexels-photo-2474661.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Grilled Chicken with Quinoa', 'calories': 450, 'protein': 38, 'carbs': 40, 'fats': 16, 'image': 'https://images.pexels.com/photos/1516415/pexels-photo-1516415.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Shrimp Pasta', 'calories': 420, 'protein': 28, 'carbs': 50, 'fats': 12, 'image': 'https://images.pexels.com/photos/1279330/pexels-photo-1279330.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Turkey Meatballs with Zucchini Noodles', 'calories': 350, 'protein': 30, 'carbs': 20, 'fats': 18, 'image': 'https://images.pexels.com/photos/1279330/pexels-photo-1279330.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Baked Cod with Sweet Potato', 'calories': 400, 'protein': 35, 'carbs': 45, 'fats': 10, 'image': 'https://images.pexels.com/photos/1516415/pexels-photo-1516415.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Chicken Fajitas', 'calories': 460, 'protein': 32, 'carbs': 40, 'fats': 20, 'image': 'https://images.pexels.com/photos/461198/pexels-photo-461198.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Vegetable Stir-fry with Tofu', 'calories': 320, 'protein': 18, 'carbs': 35, 'fats': 15, 'image': 'https://images.pexels.com/photos/2347311/pexels-photo-2347311.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Pork Tenderloin with Roasted Vegetables', 'calories': 470, 'protein': 36, 'carbs': 30, 'fats': 22, 'image': 'https://images.pexels.com/photos/1516415/pexels-photo-1516415.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Stuffed Chicken Breast', 'calories': 420, 'protein': 40, 'carbs': 25, 'fats': 18, 'image': 'https://images.pexels.com/photos/1516415/pexels-photo-1516415.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Fish Tacos', 'calories': 380, 'protein': 28, 'carbs': 35, 'fats': 16, 'image': 'https://images.pexels.com/photos/461198/pexels-photo-461198.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Eggplant Parmesan', 'calories': 390, 'protein': 22, 'carbs': 35, 'fats': 20, 'image': 'https://images.pexels.com/photos/1279330/pexels-photo-1279330.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Chicken Curry', 'calories': 440, 'protein': 35, 'carbs': 40, 'fats': 18, 'image': 'https://images.pexels.com/photos/2474661/pexels-photo-2474661.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Beef and Vegetable Kabobs', 'calories': 410, 'protein': 30, 'carbs': 25, 'fats': 22, 'image': 'https://images.pexels.com/photos/1516415/pexels-photo-1516415.jpeg?auto=compress&cs=tinysrgb&w=400'}
    ],
    'snack': [
        {'name': 'Greek Yogurt with Berries', 'calories': 150, 'protein': 12, 'carbs': 18, 'fats': 4, 'image': 'https://images.pexels.com/photos/1854652/pexels-photo-1854652.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Apple with Almond Butter', 'calories': 180, 'protein': 6, 'carbs': 20, 'fats': 10, 'image': 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Protein Smoothie', 'calories': 200, 'protein': 20, 'carbs': 15, 'fats': 8, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Mixed Nuts', 'calories': 170, 'protein': 6, 'carbs': 6, 'fats': 15, 'image': 'https://images.pexels.com/photos/1295572/pexels-photo-1295572.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Hummus with Vegetables', 'calories': 120, 'protein': 5, 'carbs': 15, 'fats': 6, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Cottage Cheese with Fruit', 'calories': 140, 'protein': 14, 'carbs': 12, 'fats': 4, 'image': 'https://images.pexels.com/photos/1854652/pexels-photo-1854652.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Trail Mix', 'calories': 160, 'protein': 5, 'carbs': 18, 'fats': 8, 'image': 'https://images.pexels.com/photos/1295572/pexels-photo-1295572.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Protein Bars', 'calories': 190, 'protein': 15, 'carbs': 20, 'fats': 7, 'image': 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Avocado Toast', 'calories': 200, 'protein': 6, 'carbs': 20, 'fats': 12, 'image': 'https://images.pexels.com/photos/566566/pexels-photo-566566.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Cheese and Crackers', 'calories': 180, 'protein': 8, 'carbs': 15, 'fats': 10, 'image': 'https://images.pexels.com/photos/1603901/pexels-photo-1603901.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Energy Balls', 'calories': 130, 'protein': 4, 'carbs': 16, 'fats': 6, 'image': 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Banana with Peanut Butter', 'calories': 190, 'protein': 8, 'carbs': 22, 'fats': 9, 'image': 'https://images.pexels.com/photos/1092730/pexels-photo-1092730.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Roasted Chickpeas', 'calories': 140, 'protein': 6, 'carbs': 22, 'fats': 4, 'image': 'https://images.pexels.com/photos/1295572/pexels-photo-1295572.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Smoothie Bowl', 'calories': 220, 'protein': 8, 'carbs': 35, 'fats': 8, 'image': 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=400'},
        {'name': 'Dark Chocolate and Almonds', 'calories': 160, 'protein': 4, 'carbs': 12, 'fats': 12, 'image': 'https://images.pexels.com/photos/1295572/pexels-photo-1295572.jpeg?auto=compress&cs=tinysrgb&w=400'}
    ]
}

# ---------------------------
# Helper Functions
# ---------------------------
def calculate_bmi(weight: float, height: float) -> Dict[str, Any]:
    """Calculate BMI and return status"""
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    
    if bmi < 18.5:
        status = "Underweight"
        category = "underweight"
    elif 18.5 <= bmi < 25:
        status = "Normal Weight"
        category = "normal"
    elif 25 <= bmi < 30:
        status = "Overweight"
        category = "overweight"
    else:
        status = "Obese"
        category = "obese"
    
    return {
        'bmi': round(bmi, 2),
        'status': status,
        'category': category
    }

def calculate_bmr(age: int, gender: str, height: float, weight: float) -> float:
    """Calculate Basal Metabolic Rate using Mifflin-St Jeor equation"""
    if gender.lower() == 'male':
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161

def calculate_tdee(bmr: float, activity_level: str) -> float:
    """Calculate Total Daily Energy Expenditure"""
    activity_factors = {
        'Sedentary': 1.2,
        'Lightly Active': 1.375,
        'Moderately Active': 1.55,
        'Very Active': 1.725,
        'Extremely Active': 1.9
    }
    return bmr * activity_factors.get(activity_level, 1.2)

def calculate_nutrition_targets(age: int, gender: str, height: float, weight: float, 
                              activity_level: str, goal: str) -> Dict[str, int]:
    """Calculate daily nutrition targets"""
    bmr = calculate_bmr(age, gender, height, weight)
    tdee = calculate_tdee(bmr, activity_level)
    
    # Adjust calories based on goal
    if goal == 'Weight Loss':
        target_calories = tdee - 500
    elif goal == 'Weight Gain':
        target_calories = tdee + 500
    else:  # Maintenance
        target_calories = tdee
    
    # Calculate macronutrients (30% protein, 40% carbs, 30% fats)
    protein = int((target_calories * 0.30) / 4)
    carbs = int((target_calories * 0.40) / 4)
    fats = int((target_calories * 0.30) / 9)
    
    return {
        'calories': int(target_calories),
        'protein': protein,
        'carbs': carbs,
        'fats': fats
    }

def select_meals(meal_type: str, max_items: int = 10, diet_type: str = None) -> List[Dict]:
    """Select meals from database"""
    meals = MEALS_DATABASE.get(meal_type, [])
    
    # For simplicity, we'll just return a random selection
    # In a real app, you might filter by diet type, nutritional targets, etc.
    selected_meals = random.sample(meals, min(len(meals), max_items))
    return selected_meals

# ---------------------------
# Sidebar for User Inputs
# ---------------------------
with st.sidebar:
    st.header("🎯 Personal Information")
    st.markdown("Enter your details to calculate your daily nutrition plan.")
    
    # User Stats
    age = st.number_input("Age", 15, 80, 28, help="Enter your current age.")
    height = st.number_input("Height (cm)", 120, 220, 170, help="Enter your height in centimeters.")
    weight = st.number_input("Weight (kg)", 40, 150, 70, help="Enter your weight in kilograms.")
    gender = st.selectbox("Gender", ["Male", "Female"])
    activity_level = st.selectbox("Activity Level", 
                                 ['Sedentary', 'Lightly Active', 'Moderately Active', 'Very Active', 'Extremely Active'])
    goal = st.selectbox("Primary Goal", ['Weight Loss', 'Maintenance', 'Weight Gain'])
    
    st.markdown("---")
    
    # Meal Preferences
    st.header("🥗 Meal Preferences")
    diet_type = st.selectbox("Diet Type", ["Any", "Vegetarian", "Non-Vegetarian"])
    max_items = st.number_input("Items to show per meal", value=10, min_value=1, max_value=15)

# ---------------------------
# Main App Interface
# ---------------------------
st.title("🎯 Ai Personalized Health & Diet Planner")
st.markdown("Your all-in-one guide to achieving your health goals with data-driven recommendations.")

# --- STEP 1: Calculate Daily Plan ---
with st.expander("STEP 1: Calculate Your Daily Plan & BMI", expanded=True):
    if st.button("Calculate My Daily Plan", use_container_width=True):
        # Calculate BMI
        bmi_result = calculate_bmi(weight, height)
        
        # Calculate nutrition targets
        nutrition_targets = calculate_nutrition_targets(age, gender, height, weight, activity_level, goal)
        
        # Store in session state
        st.session_state.bmi_result = bmi_result
        st.session_state.nutrition_targets = nutrition_targets
        
        st.success("Your personalized plan has been calculated!")

# Display BMI and nutrition results
if 'bmi_result' in st.session_state and 'nutrition_targets' in st.session_state:
    bmi_result = st.session_state.bmi_result
    nutrition_targets = st.session_state.nutrition_targets
    
    # BMI Display
    col1, col2 = st.columns([1, 2])
    with col1:
        st.metric("BMI", f"{bmi_result['bmi']}")
    with col2:
        status_color = {
            'underweight': '🔵',
            'normal': '🟢',
            'overweight': '🟡',
            'obese': '🔴'
        }
        st.info(f"{status_color.get(bmi_result['category'], '⚪')} **Status:** {bmi_result['status']}")
    
    # Nutrition Targets
    st.subheader("Your Daily Nutrition Targets")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Calories (kcal)", f"{nutrition_targets['calories']}")
    kpi2.metric("Protein (g)", f"{nutrition_targets['protein']}")
    kpi3.metric("Carbs (g)", f"{nutrition_targets['carbs']}")
    kpi4.metric("Fats (g)", f"{nutrition_targets['fats']}")

# --- STEP 2: Generate Meal Plan ---
st.markdown("---")
st.header("STEP 2: Generate Your Meal Plan")

if st.button("Generate Full Day Meal Plan", use_container_width=True):
    st.write("### Your Curated Meal Suggestions")
    st.caption("These are suggestions to help you meet your goals. Feel free to mix and match!")
    
    meal_types = ["breakfast", "lunch", "dinner", "snack"]
    meal_icons = {"breakfast": "🍳", "lunch": "🥪", "dinner": "🍝", "snack": "🍎"}
    
    for meal_type in meal_types:
        st.subheader(f"{meal_icons[meal_type]} {meal_type.title()} Suggestions")
        
        # Get meals for this type
        meals = select_meals(meal_type, max_items)
        
        if meals:
            # Display in columns
            num_columns = min(4, len(meals))
            cols = st.columns(num_columns)
            
            for i, meal in enumerate(meals):
                col = cols[i % num_columns]
                with col:
                    st.markdown(
                        f"""
                        <div class="meal-card">
                            <img src="{meal['image']}" alt="{meal['name']}">
                            <p class="meal-title">{meal['name']}</p>
                            <div class="nutrition-info">
                                🔥 Calories: {meal['calories']} kcal<br>
                                💪 Protein: {meal['protein']} g<br>
                                🍞 Carbs: {meal['carbs']} g<br>
                                🥑 Fats: {meal['fats']} g
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        else:
            st.warning(f"No {meal_type} meals found.")
        
        st.markdown("---")

else:
    st.info("After calculating your plan above, click the button to get meal suggestions.")
# --- FLOATING CHATBOT (TOP RIGHT) ---
st.components.v1.html("""
<style>

/* Floating Chatbot Icon (TOP RIGHT) */
#chatbot-icon {
    position: fixed;
    top: 20px;
    right: 25px;
    width: 65px;
    height: 65px;
    background: url('https://cdn-icons-png.flaticon.com/512/4712/4712100.png') no-repeat center center / cover;
    border-radius: 50%;
    cursor: pointer;
    z-index: 999999999;
    animation: glowPulse 2s infinite ease-in-out;
    border: 3px solid #00eaff;
}

/* Soft Glow Animation */
@keyframes glowPulse {
    0% { box-shadow: 0 0 0px #00eaff; transform: scale(1); }
    50% { box-shadow: 0 0 18px #00eaff; transform: scale(1.08); }
    100% { box-shadow: 0 0 0px #00eaff; transform: scale(1); }
}

/* Chat Window */
#chat-popup {
    display: none;
    position: fixed;
    top: 95px;
    right: 25px;
    width: 310px;
    height: 420px;
    background: #ffffff;
    border-radius: 18px;
    box-shadow: 0px 10px 30px rgba(0,0,0,0.25);
    border: 2px solid #00eaff;
    z-index: 999999999;
    overflow: hidden;
    font-family: 'Inter', sans-serif;
}

/* Header */
#chat-header {
    background: linear-gradient(135deg, #00eaff, #007bff);
    padding: 12px;
    color: white;
    font-size: 17px;
    text-align: center;
    font-weight: bold;
}

/* Messages */
#chat-body {
    height: 280px;
    padding: 12px;
    overflow-y: auto;
    background: #f6fbff;
}

.user-msg {
    background: #d0f0ff;
    padding: 8px 12px;
    border-radius: 12px;
    margin: 6px 0;
    text-align: right;
    font-size: 14px;
}

.bot-msg {
    background: #eee;
    padding: 8px 12px;
    border-radius: 12px;
    margin: 6px 0;
    font-size: 14px;
}

/* Input Area */
#chat-input {
    padding: 12px;
    background: white;
    border-top: 1px solid #ddd;
}

#chatbox_input {
    width: 100%;
    padding: 8px;
    border-radius: 12px;
    border: 1px solid #ccc;
    font-size: 14px;
}

.send-btn {
    margin-top: 8px;
    padding: 10px;
    width: 100%;
    border-radius: 12px;
    background: #00b7ff;
    border: none;
    color: white;
    cursor: pointer;
    font-weight: bold;
}
.send-btn:hover {
    background: #0093cc;
}
</style>

<!-- Floating Icon -->
<div id="chatbot-icon"></div>

<!-- Chat Window -->
<div id="chat-popup">
    <div id="chat-header">🤖 AI Health Assistant</div>
    <div id="chat-body">
        <div class="bot-msg">Hi! Ask me anything about diet & health 💙</div>
    </div>
    <div id="chat-input">
        <input id="chatbox_input" placeholder="Type your message..." />
        <button class="send-btn" onclick="sendBot()">Send</button>
    </div>
</div>

<script>
setTimeout(function(){

    const icon = document.getElementById("chatbot-icon");
    const chat = document.getElementById("chat-popup");
    const body = document.getElementById("chat-body");

    icon.onclick = function() {
        chat.style.display = (chat.style.display === "block") ? "none" : "block";
    };

    window.sendBot = function(){
        let msg = document.getElementById("chatbox_input").value.trim();
        if(msg === "") return;

        body.innerHTML += `<div class='user-msg'>${msg}</div>`;
        document.getElementById("chatbox_input").value = "";

        let reply = "";

        if(msg.includes("breakfast")){
            reply = "Great breakfast options include oats, eggs, yogurt & fruits! 🥣";
        } 
        else if(msg.includes("calories")){
            reply = "Adults need around 1800–2400 kcal/day depending on activity. 🔥";
        }
        else {
            reply = "I'm still learning… full AI version coming soon! 🤖✨";
        }

        body.innerHTML += `<div class='bot-msg'>${reply}</div>`;
        body.scrollTop = body.scrollHeight;
    }

}, 200);
</script>
""",
height=10,
)

# Footer
st.markdown("---")
st.markdown(
    """
<style>

/* Floating Chatbot Icon */
#chatbot-icon {
    position: fixed;
    bottom: 25px;
    right: 25px;
    width: 70px;
    height: 70px;
    background: url('https://cdn-icons-png.flaticon.com/512/4712/4712100.png') no-repeat center center / cover;
    border-radius: 50%;
    cursor: pointer;
    z-index: 999999;
    animation: pulse 1.5s infinite;
}

/* Tooltip (Now on TOP of screen) */
#chatbot-tooltip {
    position: fixed;
    top: 20px;         /* <<< moved to top */
    right: 30px;       /* top-right corner */
    background: #ff4444;
    color: #fff;
    padding: 10px 15px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: bold;
    display: none;
    z-index: 9999999999;  /* highest possible */
    opacity: 0;
    box-shadow: 0 4px 15px rgba(0,0,0,0.25);
    transition: opacity 0.3s ease;
}

/* Tooltip Arrow */
#chatbot-tooltip::after {
    content: "";
    position: absolute;
    top: 40px;
    right: 20px;
    border-width: 8px;
    border-style: solid;
    border-color: #ff4444 transparent transparent transparent;
}

/* Pulse animation */
@keyframes pulse {
    0% { transform: scale(1); box-shadow: 0 0 0px rgba(0, 200, 255, 0.7); }
    50% { transform: scale(1.08); box-shadow: 0 0 20px rgba(0, 200, 255, 1); }
    100% { transform: scale(1); box-shadow: 0 0 0px rgba(0, 200, 255, 0.7); }
}

/* Chat popup box */
#chat-popup {
    display: none;
    position: fixed;
    bottom: 110px;
    right: 25px;
    width: 280px;
    background: #ffffff;
    border-radius: 12px;
    padding: 15px;
    box-shadow: 0px 6px 20px rgba(0,0,0,0.15);
    z-index: 9999;
    border: 2px solid #4CAF50;
    font-family: Arial, sans-serif;
}
</style>


<!-- Chatbot Icon -->
<div id="chatbot-icon"></div>

<!-- Tooltip (TOP) -->
<div id="chatbot-tooltip">🚧 Under Development Phase</div>

<!-- Chatbot Popup -->
<div id="chat-popup">
    <strong>🤖 Hi! I'm your AI Health Assistant</strong><br>
    <p style="font-size:13px; color:#555;">(Development Mode)<br>I can answer basic questions.</p>

    <p><b>Suggested Questions:</b></p>
    <button class="suggest-btn" onclick="insertQuestion('What is a healthy breakfast?')">🥗 What is a healthy breakfast?</button>
    <button class="suggest-btn" onclick="insertQuestion('How many calories should I eat daily?')">🔥 How many calories should I eat daily?</button>
    <button class="suggest-btn" onclick="insertQuestion('Give me a quick diet tip.')">💡 Give me a quick diet tip.</button>

    <textarea id="chatbox_input"
              placeholder="Type your message..."
              style="width:100%; height:60px; margin-top:10px; border-radius:8px; border:1px solid #ccc; padding:6px;">
    </textarea>

    <button class="suggest-btn" onclick="sendDevMessage()">Send</button>
    <div id="chatbox_reply" style="margin-top:10px; font-size:13px; color:#333;"></div>
</div>


<script>
const icon = document.getElementById("chatbot-icon");
const popup = document.getElementById("chat-popup");
const tooltip = document.getElementById("chatbot-tooltip");

/* Tooltip on hover */
icon.addEventListener("mouseenter", function() {
    tooltip.style.display = "block";
    setTimeout(() => { tooltip.style.opacity = 1; }, 10);
});
icon.addEventListener("mouseleave", function() {
    tooltip.style.opacity = 0;
    setTimeout(() => { tooltip.style.display = "none"; }, 300);
});

/* Tooltip on click (2 seconds) */
icon.addEventListener("click", function() {
    tooltip.style.display = "block";
    tooltip.style.opacity = 1;

    setTimeout(() => { 
        tooltip.style.opacity = 0;
        setTimeout(() => { tooltip.style.display = "none"; }, 300);
    }, 2000);

    popup.style.display = (popup.style.display === "none" || popup.style.display === "") 
                          ? "block" : "none";
});
</script>


<!-- Footer Content -->
<div style='text-align: center; color: #333; padding: 25px; background-color: #f9f9f9; border-top: 2px solid #007bff; font-family: Arial, sans-serif;'>
    <h3 style='color: #007bff; margin-top: 0; margin-bottom: 15px;'>Developed By</h3>
    <p style='margin: 5px 0;'>
        <a href='https://www.soumyaroy.site/' style='color: #28a745; text-decoration: none; font-weight: bold;'>Biplab</a> |
        <a href='https://www.soumyaroy.site/' style='color: #28a745; text-decoration: none; font-weight: bold;'>Sneha</a> |
        <a href='https://www.soumyaroy.site/' style='color: #28a745; text-decoration: none; font-weight: bold;'>Riju</a>
    </p>
</div>

""",
unsafe_allow_html=True)
