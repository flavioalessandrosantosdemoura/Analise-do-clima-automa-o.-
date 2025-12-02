
CREATE TABLE weather_daily (
    date TEXT,
    city TEXT,
    country TEXT,
    lat REAL,
    lon REAL,
    temp_c REAL,
    temp_min_c REAL,
    temp_max_c REAL,
    humidity INTEGER,
    wind_m_s REAL,
    weather_main TEXT,
    weather_desc TEXT
);

-- Sample queries:
-- Average temperature by city
SELECT city, AVG(temp_c) AS avg_temp FROM weather_daily GROUP BY city;

-- Days with rain (weather_main like 'Rain')
SELECT * FROM weather_daily WHERE weather_main LIKE '%Rain%';
