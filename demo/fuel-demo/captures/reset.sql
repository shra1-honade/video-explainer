DELETE FROM food_entries WHERE user_id=1 AND DATE(logged_at)=current_date AND meal_type='dinner';
