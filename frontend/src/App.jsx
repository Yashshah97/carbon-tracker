import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard');
  const [userId, setUserId] = useState(1);
  const [stats, setStats] = useState(null);
  const [offsets, setOffsets] = useState([]);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/carbon/stats/${userId}`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const fetchOffsets = async () => {
    try {
      const response = await axios.get(`${API_URL}/marketplace/offsets`);
      setOffsets(response.data);
    } catch (error) {
      console.error('Error fetching offsets:', error);
    }
  };

  React.useEffect(() => {
    if (currentPage === 'dashboard') {
      fetchStats();
    } else if (currentPage === 'marketplace') {
      fetchOffsets();
    }
  }, [currentPage, userId]);

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <h1>🌍 Carbon Footprint Tracker</h1>
        <nav style={styles.nav}>
          <button
            onClick={() => setCurrentPage('dashboard')}
            style={{
              ...styles.navBtn,
              backgroundColor: currentPage === 'dashboard' ? '#4CAF50' : '#ddd'
            }}
          >
            Dashboard
          </button>
          <button
            onClick={() => setCurrentPage('calculator')}
            style={{
              ...styles.navBtn,
              backgroundColor: currentPage === 'calculator' ? '#4CAF50' : '#ddd'
            }}
          >
            Calculator
          </button>
          <button
            onClick={() => setCurrentPage('marketplace')}
            style={{
              ...styles.navBtn,
              backgroundColor: currentPage === 'marketplace' ? '#4CAF50' : '#ddd'
            }}
          >
            Marketplace
          </button>
        </nav>
      </header>

      <main style={styles.main}>
        {currentPage === 'dashboard' && <Dashboard stats={stats} userId={userId} />}
        {currentPage === 'calculator' && <Calculator userId={userId} />}
        {currentPage === 'marketplace' && <Marketplace offsets={offsets} userId={userId} />}
      </main>
    </div>
  );
}

function Dashboard({ stats, userId }) {
  return (
    <div style={styles.section}>
      <h2>Your Carbon Dashboard</h2>
      {stats ? (
        <div style={styles.grid}>
          <div style={styles.card}>
            <h3>Total Emissions</h3>
            <p style={styles.bigNumber}>{stats.total_emissions.toFixed(2)}</p>
            <p>kg CO₂e</p>
          </div>
          <div style={styles.card}>
            <h3>Monthly Average</h3>
            <p style={styles.bigNumber}>{stats.monthly_average.toFixed(2)}</p>
            <p>kg CO₂e</p>
          </div>
          <div style={styles.card}>
            <h3>Annual Total</h3>
            <p style={styles.bigNumber}>{stats.annual_total.toFixed(2)}</p>
            <p>kg CO₂e</p>
          </div>
          <div style={styles.card}>
            <h3>By Category</h3>
            {Object.entries(stats.by_category).map(([cat, val]) => (
              <p key={cat}>{cat}: {val.toFixed(2)} kg</p>
            ))}
          </div>
        </div>
      ) : (
        <p>Loading statistics...</p>
      )}
    </div>
  );
}

function Calculator({ userId }) {
  const [formData, setFormData] = useState({
    transportation_miles: 0,
    electricity_kwh: 0,
    natural_gas_therms: 0,
    water_gallons: 0
  });
  const [result, setResult] = useState(null);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: parseFloat(e.target.value) || 0
    });
  };

  const handleCalculate = async () => {
    try {
      const response = await axios.post(`${API_URL}/carbon/calculate`, formData);
      setResult(response.data);
    } catch (error) {
      console.error('Error calculating emissions:', error);
    }
  };

  return (
    <div style={styles.section}>
      <h2>Carbon Footprint Calculator</h2>
      <div style={styles.form}>
        <div style={styles.formGroup}>
          <label>Transportation (miles)</label>
          <input
            type="number"
            name="transportation_miles"
            value={formData.transportation_miles}
            onChange={handleChange}
          />
        </div>
        <div style={styles.formGroup}>
          <label>Electricity (kWh)</label>
          <input
            type="number"
            name="electricity_kwh"
            value={formData.electricity_kwh}
            onChange={handleChange}
          />
        </div>
        <div style={styles.formGroup}>
          <label>Natural Gas (therms)</label>
          <input
            type="number"
            name="natural_gas_therms"
            value={formData.natural_gas_therms}
            onChange={handleChange}
          />
        </div>
        <div style={styles.formGroup}>
          <label>Water (gallons)</label>
          <input
            type="number"
            name="water_gallons"
            value={formData.water_gallons}
            onChange={handleChange}
          />
        </div>
        <button onClick={handleCalculate} style={styles.button}>
          Calculate Emissions
        </button>
      </div>

      {result && (
        <div style={styles.result}>
          <h3>Results</h3>
          <p>Total: {result.total_kg_co2e.toFixed(2)} kg CO₂e</p>
          <p>({result.total_metric_tons.toFixed(3)} metric tons)</p>
          <h4>Breakdown:</h4>
          {Object.entries(result.breakdown).map(([key, val]) => (
            <p key={key}>{key}: {val.toFixed(2)} kg</p>
          ))}
        </div>
      )}
    </div>
  );
}

function Marketplace({ offsets, userId }) {
  const handlePurchase = async (offsetId) => {
    try {
      const response = await axios.post(`${API_URL}/marketplace/purchase`, {
        user_id: userId,
        offset_id: offsetId,
        units_purchased: 1
      });
      alert(`Successfully purchased 1 unit for $${response.data.cost_usd}`);
    } catch (error) {
      console.error('Error purchasing offset:', error);
      alert('Error purchasing offset');
    }
  };

  return (
    <div style={styles.section}>
      <h2>Carbon Offset Marketplace</h2>
      <div style={styles.grid}>
        {offsets.map(offset => (
          <div key={offset.id} style={styles.card}>
            <h3>{offset.title}</h3>
            <p>{offset.description}</p>
            <p>Category: {offset.category}</p>
            <p>Price: ${offset.price_per_unit} per unit</p>
            <p>Available: {offset.available_units} units</p>
            <p>CO₂ Reduction: {offset.co2_reduction_per_unit} kg/unit</p>
            <button
              onClick={() => handlePurchase(offset.id)}
              style={styles.button}
              disabled={offset.available_units === 0}
            >
              {offset.available_units > 0 ? 'Purchase' : 'Sold Out'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

const styles = {
  app: {
    fontFamily: 'Arial, sans-serif',
    backgroundColor: '#f5f5f5',
    minHeight: '100vh'
  },
  header: {
    backgroundColor: '#2c3e50',
    color: 'white',
    padding: '20px',
    textAlign: 'center'
  },
  nav: {
    marginTop: '10px',
    display: 'flex',
    justifyContent: 'center',
    gap: '10px'
  },
  navBtn: {
    padding: '10px 20px',
    border: 'none',
    cursor: 'pointer',
    borderRadius: '4px'
  },
  main: {
    maxWidth: '1200px',
    margin: '20px auto',
    padding: '20px'
  },
  section: {
    backgroundColor: 'white',
    padding: '20px',
    borderRadius: '8px',
    boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
    gap: '20px',
    marginTop: '20px'
  },
  card: {
    backgroundColor: '#f9f9f9',
    padding: '20px',
    borderRadius: '8px',
    border: '1px solid #ddd'
  },
  bigNumber: {
    fontSize: '28px',
    fontWeight: 'bold',
    color: '#4CAF50',
    margin: '10px 0'
  },
  form: {
    maxWidth: '500px',
    marginTop: '20px'
  },
  formGroup: {
    marginBottom: '15px'
  },
  button: {
    backgroundColor: '#4CAF50',
    color: 'white',
    padding: '10px 20px',
    border: 'none',
    borderRadius: '4px',
    cursor: 'pointer',
    fontSize: '16px'
  },
  result: {
    backgroundColor: '#e8f5e9',
    padding: '15px',
    borderRadius: '4px',
    marginTop: '20px'
  }
};

export default App;
